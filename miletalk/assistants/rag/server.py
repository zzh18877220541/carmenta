"""
RAG 协议兼容服务器 — 基于向量检索 + BM25 混合检索的车机助手

符合 ASSISTANT_PROTOCOL.md v1.1 协议的 HTTP 服务器。

架构改造依据 27 篇论文实验配置的最佳实践：
- Embedding: text-embedding-3-small (OpenAI) 或 bge-base-en-v1.5 (本地)
- 向量存储: FAISS (持久化)
- 检索: Dense + BM25 + RRF 混合 (可配置)
- 分块: turn / session / fixed_token 三种策略 (可配置)

依赖：pip install openai fastapi uvicorn faiss-cpu rank-bm25 numpy

端口：8002

环境变量：
    BASE_URL            LLM API 地址
    API_KEY             LLM API Key
    LLM_MODEL           LLM 模型名称
    RAG_EMBEDDING_BACKEND   embedding 后端: openai (默认) | bge
    RAG_RETRIEVAL_MODE      检索模式: dense | sparse | hybrid (默认)
    RAG_CHUNK_STRATEGY      分块策略: turn (默认) | session | fixed_token
    RAG_CHUNK_SIZE          fixed_token 分块大小 (默认 512)
    RAG_CHUNK_OVERLAP       fixed_token 重叠大小 (默认 64)
    RAG_TOP_K               检索 top-k (默认 5)
    RAG_PERSIST_DIR         FAISS 持久化目录 (默认 .rag_data)
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _t(key: str, **kwargs):
    """Lazy-import i18n helper to avoid circular import at module load."""
    from miletalk.i18n import t
    return t(key, **kwargs)


# ============================================================
# 配置
# ============================================================

BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1")
API_KEY = os.getenv("API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "5"))
RAG_PERSIST_DIR = os.getenv("RAG_PERSIST_DIR", ".rag_data")

# ============================================================
# 延迟初始化的全局对象
# ============================================================

_llm_client = None
_embedding_backend = None


def get_llm_client():
    global _llm_client
    if _llm_client is None:
        from openai import OpenAI
        _llm_client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
        logger.info(f"LLM 客户端初始化: {BASE_URL} / {LLM_MODEL}")
    return _llm_client


def get_embedding():
    global _embedding_backend
    if _embedding_backend is None:
        from miletalk.assistants.rag.embedding import get_embedding_backend
        _embedding_backend = get_embedding_backend()
    return _embedding_backend


# ============================================================
# 用户级检索器管理
# ============================================================

_user_retrievers: Dict[str, "HybridRetriever"] = {}


def get_user_retriever(user_id: str):
    from miletalk.assistants.rag.retriever import HybridRetriever
    if user_id not in _user_retrievers:
        emb = get_embedding()
        persist = Path(RAG_PERSIST_DIR) / user_id if RAG_PERSIST_DIR else None
        retriever = HybridRetriever(
            dimension=emb.dimension,
            persist_dir=str(persist) if persist else None,
        )
        if persist:
            retriever.load()
        _user_retrievers[user_id] = retriever
    return _user_retrievers[user_id]


# ============================================================
# 工具定义（从 miletalk.core.tools 动态生成）
# ============================================================

_tools_cache = None


def get_openai_tools():
    global _tools_cache
    if _tools_cache is not None:
        return _tools_cache

    try:
        from langchain_core.utils.function_calling import convert_to_openai_function
        from miletalk.core.tools import get_all_tools

        tools = get_all_tools()
        openai_tools = []
        for tool in tools:
            try:
                openai_func = convert_to_openai_function(tool)
                openai_tools.append({"type": "function", "function": openai_func})
            except Exception as e:
                logger.warning(f"工具 {tool.name} 转换失败: {e}")

        logger.info(f"加载了 {len(openai_tools)} 个工具")
        _tools_cache = openai_tools
        return openai_tools
    except ImportError as e:
        logger.warning(f"无法加载 miletalk 工具: {e}")
        return []


def execute_tool(name: str, arguments: Dict[str, Any], current_time: datetime = None) -> str:
    try:
        from miletalk.core.tools import get_tool_by_name, set_current_time

        if current_time:
            set_current_time(current_time)

        tool = get_tool_by_name(name)
        if tool is None:
            return json.dumps({"error": f"{_t('unknown_tool')}: {name}"}, ensure_ascii=False)

        result = tool.invoke(arguments)
        return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
    except Exception as e:
        logger.error(f"工具执行失败: {name} - {e}")
        return json.dumps({"error": f"{_t('tool_exec_failed')}: {str(e)}"}, ensure_ascii=False)


# ============================================================
# 分块辅助
# ============================================================

def _index_chunks(user_id: str, chunks):
    """将 chunks 批量索引到检索器"""
    if not chunks:
        return
    retriever = get_user_retriever(user_id)
    emb = get_embedding()

    texts = [c.text for c in chunks]
    embeddings = emb.embed_batch(texts)

    valid_texts = []
    valid_embeddings = []
    valid_metadata = []
    for text, embedding, chunk in zip(texts, embeddings, chunks):
        if embedding:
            valid_texts.append(text)
            valid_embeddings.append(embedding)
            valid_metadata.append(chunk.metadata)

    if valid_texts:
        retriever.add_batch(valid_texts, valid_embeddings, valid_metadata)
        logger.info(f"索引 {len(valid_texts)} 个 chunk (user={user_id}, 总量={len(retriever)})")


# ============================================================
# 请求/响应模型
# ============================================================

class ChatRequest(BaseModel):
    message: str = Field(..., description="用户消息文本")
    user_id: str = Field(..., description="用户唯一标识")
    session_id: Optional[str] = Field(None, description="会话标识")
    current_time: str = Field(..., description="ISO 8601 格式的模拟时间")
    current_location: Optional[Dict[str, Any]] = Field(None, description="当前位置 {name, coordinates: [lng, lat]}")
    user_city: Optional[str] = Field(None, description="用户所在城市")
    scenario_description: Optional[str] = Field(None, description="当前驾驶场景描述")
    recent_conversation: Optional[str] = Field(None, description="最近 2 轮对话历史（格式化文本）")


class ResetRequest(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    target: str = Field("all", description="重置目标: all, memory, conversation")


class SessionRequest(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    session_id: str = Field(..., description="会话 ID")
    current_time: Optional[str] = Field(None, description="ISO 8601 格式的模拟时间")


# ============================================================
# FastAPI 应用
# ============================================================

app = FastAPI(
    title="RAG Assistant Protocol Server",
    description="基于混合检索 (FAISS + BM25 + RRF) 的车机助手，符合 MileTalk Assistant Protocol v1.1",
    version="2.0.0",
)

_sessions: Dict[str, Dict] = {}
_session_history: Dict[str, List[Dict]] = {}


@app.get("/health")
async def health():
    emb = get_embedding()
    retrieval_mode = os.getenv("RAG_RETRIEVAL_MODE", "hybrid")
    chunk_strategy = os.getenv("RAG_CHUNK_STRATEGY", "turn")
    return {
        "status": "ok",
        "version": "2.0.0",
        "llm_model": LLM_MODEL,
        "embedding": emb.name,
        "retrieval_mode": retrieval_mode,
        "chunk_strategy": chunk_strategy,
        "top_k": RAG_TOP_K,
    }


@app.post("/reset")
async def reset(request: ResetRequest):
    user_id = request.user_id

    if request.target in ["all", "memory"]:
        if user_id in _user_retrievers:
            _user_retrievers[user_id].clear()
            logger.info(f"已清空用户 {user_id} 的检索器")

    if request.target in ["all", "conversation"]:
        keys_to_delete = [k for k in _session_history if k.startswith(user_id)]
        for k in keys_to_delete:
            del _session_history[k]
        session_keys = [k for k in _sessions if k.startswith(user_id)]
        for k in session_keys:
            del _sessions[k]

    return {"success": True, "message": f"User {user_id} data has been reset"}


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    核心对话接口 — RAG 增强

    流程：
    1. 检索相关历史上下文 (Dense + BM25 + RRF)
    2. 构建增强 prompt
    3. LLM 生成回复 (Function Calling)
    4. 按分块策略索引当前轮次
    """
    try:
        current_time = datetime.fromisoformat(request.current_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid current_time format")

    # ===== 同步跨进程状态 =====
    try:
        from miletalk.core.tools import set_current_time, set_world_context, set_recent_conversation, set_navigation_tools, get_navigation_tools

        set_current_time(current_time)
        set_world_context(
            user_city=request.user_city or _t("unknown"),
            scenario_description=request.scenario_description or "",
        )
        set_recent_conversation(request.recent_conversation or "")

        if request.current_location:
            from miletalk.core.amap_client import set_stage_locations, is_navigation_initialized
            from miletalk.core.models import Location
            coords = request.current_location.get("coordinates")
            name = request.current_location.get("name", _t("current_location"))
            if coords and len(coords) >= 2:
                loc = Location(type="origin", name=name, coordinates=tuple(coords[:2]))
                if not is_navigation_initialized():
                    set_stage_locations([loc])

        from miletalk.core.navigationtools import NavigationTools
        if get_navigation_tools() is None:
            set_navigation_tools(NavigationTools())
        else:
            get_navigation_tools().load_records()
    except Exception as e:
        logger.warning(f"同步跨进程状态失败: {e}")

    user_id = request.user_id
    session_key = f"{user_id}:{request.session_id}" if request.session_id else user_id

    retriever = get_user_retriever(user_id)

    if session_key not in _session_history:
        _session_history[session_key] = []
    history = _session_history[session_key]

    # ===== 1. 检索相关上下文 =====
    retrieved_context = ""
    if len(retriever) > 0:
        emb = get_embedding()
        query_embedding = emb.embed(request.message)
        if query_embedding:
            results = retriever.search(
                query=request.message,
                query_embedding=query_embedding,
                top_k=RAG_TOP_K,
            )
            if results:
                context_parts = [f"- {doc}" for doc, score, meta in results]
                retrieved_context = "\n".join(context_parts)
                logger.info(f"检索到 {len(results)} 条上下文 (mode={retriever.mode})")

    # ===== 2. 构建系统提示词 =====
    from miletalk.configs.paths import get_prompts_dir
    prompt_path = get_prompts_dir("RAG") / "rag_system.md"
    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()
    system_prompt = system_prompt.replace("{current_time}", current_time.strftime("%Y-%m-%d %H:%M:%S"))

    if retrieved_context:
        system_prompt += f"\n\n## {_t('rag_context_header')}\n{retrieved_context}\n"

    # ===== 3. 构建消息 =====
    messages = [{"role": "system", "content": system_prompt}]
    recent_history = history[-6:] if len(history) > 6 else history
    for turn in recent_history:
        messages.append(turn)
    messages.append({"role": "user", "content": request.message})

    # ===== 4. LLM 调用 + Function Calling =====
    llm = get_llm_client()
    tool_calls_log = []
    max_iterations = 5
    tools = get_openai_tools()

    for _ in range(max_iterations):
        try:
            response = llm.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                tools=tools if tools else None,
                tool_choice="auto" if tools else None,
                temperature=0.7,
            )
        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            return {
                "success": False,
                "response": f"{_t('error_prefix')}{str(e)}",
                "error": str(e),
            }

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            break

        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            try:
                tool_args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                tool_args = {}

            tool_result_str = execute_tool(tool_name, tool_args, current_time)

            try:
                tool_result = json.loads(tool_result_str)
            except json.JSONDecodeError:
                tool_result = tool_result_str

            tool_calls_log.append({
                "name": tool_name,
                "arguments": tool_args,
                "result": tool_result,
            })

            logger.info(f"工具调用: {tool_name}({tool_args}) -> {tool_result_str[:200]}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result_str,
            })

    # ===== 5. 提取回复 =====
    final_response = assistant_message.content or ""

    # ===== 6. 保存对话历史 =====
    history.append({"role": "user", "content": request.message})
    history.append({"role": "assistant", "content": final_response})

    # ===== 7. 按分块策略索引 =====
    from miletalk.assistants.rag.chunking import (
        get_chunk_strategy, ChunkStrategy,
        chunk_turn, chunk_session, chunk_fixed_token,
        get_chunk_size, get_chunk_overlap,
    )

    strategy = get_chunk_strategy()
    turn_meta = {"time": current_time.isoformat(), "session": session_key}

    if strategy == ChunkStrategy.TURN:
        chunks = chunk_turn(request.message, final_response, turn_meta)
        _index_chunks(user_id, chunks)
    # session 和 fixed_token 在 /session/end 时索引

    # 持久化
    retriever.save()

    logger.info(f"检索器大小: {len(retriever)}")

    return {
        "success": True,
        "response": final_response,
        "tool_calls": tool_calls_log if tool_calls_log else None,
    }


@app.post("/session/start")
async def session_start(request: SessionRequest):
    session_key = f"{request.user_id}:{request.session_id}"
    _sessions[session_key] = {
        "start_time": request.current_time or datetime.now().isoformat(),
        "turns": 0,
    }
    if session_key not in _session_history:
        _session_history[session_key] = []

    logger.info(f"会话开始: {session_key}")
    return {"success": True, "session_id": request.session_id}


@app.post("/session/end")
async def session_end(request: SessionRequest):
    session_key = f"{request.user_id}:{request.session_id}"
    _sessions.pop(session_key, {})
    history = _session_history.get(session_key, [])
    turns = len(history) // 2

    # session / fixed_token 策略在会话结束时索引
    from miletalk.assistants.rag.chunking import (
        get_chunk_strategy, ChunkStrategy,
        chunk_session, chunk_fixed_token,
        get_chunk_size, get_chunk_overlap,
    )

    strategy = get_chunk_strategy()
    session_meta = {"session": session_key, "time": request.current_time or datetime.now().isoformat()}

    if strategy == ChunkStrategy.SESSION and history:
        chunks = chunk_session(history, session_meta)
        _index_chunks(request.user_id, chunks)
        retriever = get_user_retriever(request.user_id)
        retriever.save()
    elif strategy == ChunkStrategy.FIXED_TOKEN and history:
        chunks = chunk_fixed_token(
            history, session_meta,
            chunk_size=get_chunk_size(),
            chunk_overlap=get_chunk_overlap(),
        )
        _index_chunks(request.user_id, chunks)
        retriever = get_user_retriever(request.user_id)
        retriever.save()

    logger.info(f"会话结束: {session_key}, {turns} 轮, 分块策略={strategy.value}")
    return {
        "success": True,
        "session_summary": _t("session_summary", turns=turns),
    }


@app.get("/capabilities")
async def capabilities():
    emb = get_embedding()
    retrieval_mode = os.getenv("RAG_RETRIEVAL_MODE", "hybrid")
    chunk_strategy = os.getenv("RAG_CHUNK_STRATEGY", "turn")
    return {
        "protocol_version": "1.1",
        "assistant_name": "RAGAssistant",
        "assistant_version": "2.0.0",
        "response_format": {
            "text_field": "response",
            "tool_calls": {
                "enabled": True,
                "field": "tool_calls",
                "structure": {
                    "name_field": "name",
                    "args_fields": ["arguments"],
                    "result_field": "result",
                },
            },
            "memory_operations": {"enabled": False},
        },
        "features": {
            "time_injection": True,
            "session_management": True,
            "rag_retrieval": True,
            "embedding": {"model": emb.name, "dimension": emb.dimension},
            "retrieval_mode": retrieval_mode,
            "chunk_strategy": chunk_strategy,
        },
    }


# ============================================================
# 启动入口
# ============================================================

if __name__ == "__main__":
    import uvicorn

    if not API_KEY:
        logger.warning("API_KEY 未设置，LLM 调用可能失败")

    emb = get_embedding()
    retrieval_mode = os.getenv("RAG_RETRIEVAL_MODE", "hybrid")
    chunk_strategy = os.getenv("RAG_CHUNK_STRATEGY", "turn")

    logger.info("=" * 60)
    logger.info("启动 RAG Assistant v2.0 服务...")
    logger.info(f"  LLM:       {BASE_URL} / {LLM_MODEL}")
    logger.info(f"  Embedding: {emb.name} ({emb.dimension}维)")
    logger.info(f"  检索模式:  {retrieval_mode}")
    logger.info(f"  分块策略:  {chunk_strategy}")
    logger.info(f"  Top-K:     {RAG_TOP_K}")
    logger.info(f"  持久化:    {RAG_PERSIST_DIR}")
    logger.info("=" * 60)

    uvicorn.run(app, host="0.0.0.0", port=8002)
