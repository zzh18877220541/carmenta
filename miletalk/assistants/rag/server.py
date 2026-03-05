"""
RAG 协议兼容服务器 - 基于向量检索的车机助手

符合 ASSISTANT_PROTOCOL.md v1.1 协议的 HTTP 服务器。
使用 TEI (Text Embeddings Inference) + Qwen3-Embedding-8B 进行向量检索。

依赖：pip install openai fastapi uvicorn requests

端口：8002（避免与 mem0 的 8001 冲突）

启动步骤：
1. 先启动 TEI 服务（Qwen3-Embedding-8B）：
   docker run --gpus all -p 8080:80 -v hf_cache:/data \\
       ghcr.io/huggingface/text-embeddings-inference:1.7.2 \\
       --model-id Qwen/Qwen3-Embedding-8B --dtype float16

2. 再启动 RAG 服务：
   python -m miletalk.assistants.rag.server
"""

import os
import json
import math
import logging
import requests
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple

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

# LLM 配置
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1")
API_KEY = os.getenv("API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

# TEI 服务地址（Qwen3-Embedding-8B）
TEI_ENDPOINT = os.getenv("TEI_ENDPOINT", "http://localhost:8080")

RAG_TOP_K = int(os.getenv("RAG_TOP_K", "5"))

# ============================================================
# 客户端初始化（延迟加载）
# ============================================================

_llm_client = None


def get_llm_client():
    """延迟初始化 LLM 客户端"""
    global _llm_client
    if _llm_client is None:
        from openai import OpenAI
        _llm_client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
        logger.info(f"LLM 客户端初始化成功: {BASE_URL}")
    return _llm_client


# ============================================================
# 简单向量存储（内存）
# ============================================================

class SimpleVectorStore:
    """
    简单的内存向量存储
    使用余弦相似度进行检索
    """
    
    def __init__(self):
        self.documents: List[str] = []
        self.embeddings: List[List[float]] = []
        self.metadata: List[Dict] = []
    
    def add(self, text: str, embedding: List[float], metadata: Dict = None):
        """添加文档到存储"""
        self.documents.append(text)
        self.embeddings.append(embedding)
        self.metadata.append(metadata or {})
    
    def search(self, query_embedding: List[float], top_k: int = 3) -> List[Tuple[str, float, Dict]]:
        """
        使用余弦相似度搜索最相关的文档
        
        Returns:
            List of (document, similarity_score, metadata)
        """
        if not self.embeddings:
            return []
        
        similarities = []
        for i, doc_embedding in enumerate(self.embeddings):
            sim = self._cosine_similarity(query_embedding, doc_embedding)
            similarities.append((self.documents[i], sim, self.metadata[i], i))
        
        # 按相似度降序排序
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # 返回 top_k 结果
        return [(doc, sim, meta) for doc, sim, meta, _ in similarities[:top_k]]
    
    def clear(self):
        """清空存储"""
        self.documents = []
        self.embeddings = []
        self.metadata = []
    
    def __len__(self):
        return len(self.documents)
    
    @staticmethod
    def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)


# 用户向量存储（每个用户一个独立的存储）
_user_stores: Dict[str, SimpleVectorStore] = {}


def get_user_store(user_id: str) -> SimpleVectorStore:
    """获取用户的向量存储（不存在则创建）"""
    if user_id not in _user_stores:
        _user_stores[user_id] = SimpleVectorStore()
    return _user_stores[user_id]


# ============================================================
# Embedding 函数（TEI + Qwen3-Embedding-8B）
# ============================================================

# Qwen3 推荐的检索指令
QUERY_INSTRUCT = "Given a user query, retrieve relevant conversation history"


def get_embedding(text: str, is_query: bool = False) -> List[float]:
    """
    通过 TEI 获取 embedding（Qwen3-Embedding-8B）
    
    Args:
        text: 要编码的文本
        is_query: 是否是查询文本（查询使用 instruct-aware 功能）
    """
    try:
        # Qwen3 推荐：查询使用 instruct，文档不使用
        if is_query:
            input_text = f"Instruct: {QUERY_INSTRUCT}\nQuery: {text}"
        else:
            input_text = text
        
        response = requests.post(
            f"{TEI_ENDPOINT}/embed",
            json={"inputs": input_text},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response.raise_for_status()
        
        # TEI 返回格式: [[embedding]] 或 [embedding]
        result = response.json()
        if isinstance(result, list) and len(result) > 0:
            if isinstance(result[0], list):
                return result[0]
            return result
        return []
    except Exception as e:
        logger.error(f"TEI Embedding 获取失败: {e}")
        return []


def get_embeddings_batch(texts: List[str], is_query: bool = False) -> List[List[float]]:
    """
    通过 TEI 批量获取 embeddings
    """
    if not texts:
        return []
    
    try:
        # 应用指令格式
        if is_query:
            input_texts = [f"Instruct: {QUERY_INSTRUCT}\nQuery: {t}" for t in texts]
        else:
            input_texts = texts
        
        response = requests.post(
            f"{TEI_ENDPOINT}/embed",
            json={"inputs": input_texts},
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logger.error(f"TEI 批量 Embedding 获取失败: {e}")
        return [[] for _ in texts]


# ============================================================
# 工具定义（从 miletalk.core.tools 动态生成）
# ============================================================

_tools_cache = None


def get_openai_tools():
    """从 miletalk.core.tools 获取工具并转换为 OpenAI Function Calling 格式"""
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
    """执行工具调用"""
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
    description="基于向量检索的车机助手服务，符合 MileTalk Assistant Protocol v1.1",
    version="1.0.0",
)

# 会话状态
_sessions: Dict[str, Dict] = {}
# 会话历史（用于 RAG 索引）
_session_history: Dict[str, List[Dict]] = {}


@app.get("/health")
async def health():
    """健康检查端点"""
    health_info = {
        "status": "ok",
        "version": "1.0.0",
        "llm_model": LLM_MODEL,
        "embedding": "Qwen3-Embedding-8B (TEI)",
        "tei_endpoint": TEI_ENDPOINT,
    }
    
    # 检查 TEI 服务状态
    try:
        resp = requests.get(f"{TEI_ENDPOINT}/health", timeout=5)
        health_info["tei_status"] = "ok" if resp.status_code == 200 else "error"
    except Exception as e:
        health_info["tei_status"] = f"unreachable: {str(e)}"
    
    return health_info


@app.post("/reset")
async def reset(request: ResetRequest):
    """重置用户数据"""
    user_id = request.user_id
    
    if request.target in ["all", "memory"]:
        # 清空向量存储
        if user_id in _user_stores:
            _user_stores[user_id].clear()
            logger.info(f"已清空用户 {user_id} 的向量存储")
    
    if request.target in ["all", "conversation"]:
        # 清空会话历史
        keys_to_delete = [k for k in _session_history if k.startswith(user_id)]
        for k in keys_to_delete:
            del _session_history[k]
        
        # 清空会话状态
        session_keys = [k for k in _sessions if k.startswith(user_id)]
        for k in session_keys:
            del _sessions[k]
    
    return {"success": True, "message": f"User {user_id} data has been reset"}


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    核心对话接口 - RAG 增强
    
    流程：
    1. 索引历史对话到向量存储
    2. 检索相关上下文
    3. 构建增强提示词
    4. LLM 生成回复（支持 Function Calling）
    """
    try:
        current_time = datetime.fromisoformat(request.current_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid current_time format")
    
    # ===== 同步跨进程状态（pipeline 进程 → server 子进程） =====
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
    
    # 获取用户的向量存储
    store = get_user_store(user_id)
    
    # 获取会话历史
    if session_key not in _session_history:
        _session_history[session_key] = []
    history = _session_history[session_key]
    
    # 1. 检索相关上下文（如果有历史数据）
    retrieved_context = ""
    if len(store) > 0:
        # 使用 is_query=True 来启用 Qwen3 的 instruct-aware 功能
        query_embedding = get_embedding(request.message, is_query=True)
        if query_embedding:
            results = store.search(query_embedding, top_k=RAG_TOP_K)
            if results:
                context_parts = []
                for doc, score, meta in results:
                    if score > 0.3:  # 降低阈值，Qwen3 的相似度分布可能不同
                        context_parts.append(f"- {doc} (相似度: {score:.2f})")
                if context_parts:
                    retrieved_context = "\n".join(context_parts)
                    logger.info(f"检索到 {len(context_parts)} 条相关上下文")
    
    # 2. 构建系统提示词（从文件加载）
    from miletalk.configs.paths import get_prompts_dir
    prompt_path = get_prompts_dir("RAG") / "rag_system.md"
    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()
    system_prompt = system_prompt.replace("{current_time}", current_time.strftime("%Y-%m-%d %H:%M:%S"))

    if retrieved_context:
        system_prompt += f"\n\n## {_t('rag_context_header')}\n{retrieved_context}\n"

    # 3. 构建消息
    messages = [{"role": "system", "content": system_prompt}]
    
    # 添加近几轮对话历史（保持连贯性）
    recent_history = history[-6:] if len(history) > 6 else history
    for turn in recent_history:
        messages.append(turn)
    
    # 添加当前用户消息
    messages.append({"role": "user", "content": request.message})
    
    # 4. LLM 调用 + Function Calling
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
                "error": str(e)
            }
        
        assistant_message = response.choices[0].message
        
        # 如果没有工具调用，结束循环
        if not assistant_message.tool_calls:
            break
        
        # 处理工具调用
        messages.append(assistant_message)
        
        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            try:
                tool_args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                tool_args = {}
            
            # 执行工具
            tool_result_str = execute_tool(tool_name, tool_args, current_time)
            
            # 解析结果用于记录
            try:
                tool_result = json.loads(tool_result_str)
            except json.JSONDecodeError:
                tool_result = tool_result_str
            
            tool_calls_log.append({
                "name": tool_name,
                "arguments": tool_args,
                "result": tool_result
            })
            
            logger.info(f"工具调用: {tool_name}({tool_args}) -> {tool_result_str[:200]}")
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result_str
            })
    
    # 5. 提取最终回复
    final_response = assistant_message.content or ""
    
    # 6. 保存对话到历史
    history.append({"role": "user", "content": request.message})
    history.append({"role": "assistant", "content": final_response})
    
    # 7. 将对话添加到向量存储（用于后续检索）
    # 索引用户消息（is_query=False，作为文档存储）
    user_embedding = get_embedding(request.message, is_query=False)
    if user_embedding:
        store.add(
            f"{_t('rag_user_prefix')}: {request.message}",
            user_embedding,
            {"role": "user", "time": current_time.isoformat()}
        )
    
    # 索引助手回复
    if final_response:
        assistant_embedding = get_embedding(final_response, is_query=False)
        if assistant_embedding:
            store.add(
                f"{_t('rag_assistant_prefix')}: {final_response}",
                assistant_embedding,
                {"role": "assistant", "time": current_time.isoformat()}
            )
    
    logger.info(f"向量存储大小: {len(store)}")
    
    return {
        "success": True,
        "response": final_response,
        "tool_calls": tool_calls_log if tool_calls_log else None,
    }


@app.post("/session/start")
async def session_start(request: SessionRequest):
    """会话开始"""
    session_key = f"{request.user_id}:{request.session_id}"
    _sessions[session_key] = {
        "start_time": request.current_time or datetime.now().isoformat(),
        "turns": 0
    }
    
    # 初始化会话历史
    if session_key not in _session_history:
        _session_history[session_key] = []
    
    logger.info(f"会话开始: {session_key}")
    return {"success": True, "session_id": request.session_id}


@app.post("/session/end")
async def session_end(request: SessionRequest):
    """会话结束"""
    session_key = f"{request.user_id}:{request.session_id}"
    session_info = _sessions.pop(session_key, {})
    turns = len(_session_history.get(session_key, [])) // 2
    
    logger.info(f"会话结束: {session_key}, 共 {turns} 轮对话")
    return {
        "success": True,
        "session_summary": _t("session_summary", turns=turns)
    }


@app.get("/capabilities")
async def capabilities():
    """能力声明端点"""
    return {
        "protocol_version": "1.1",
        "assistant_name": "RAGAssistant",
        "assistant_version": "1.0.0",
        "response_format": {
            "text_field": "response",
            "tool_calls": {
                "enabled": True,
                "field": "tool_calls",
                "structure": {
                    "name_field": "name",
                    "args_fields": ["arguments"],
                    "result_field": "result"
                }
            },
            "memory_operations": {
                "enabled": False
            }
        },
        "features": {
            "time_injection": True,
            "session_management": True,
            "rag_retrieval": True,
            "embedding": {
                "model": "Qwen/Qwen3-Embedding-8B",
                "tei_endpoint": TEI_ENDPOINT,
                "instruct_aware": True,
            },
        }
    }


# ============================================================
# 启动入口
# ============================================================

if __name__ == "__main__":
    import uvicorn
    
    if not API_KEY:
        logger.warning("API_KEY 未设置，LLM 调用可能失败")
    
    logger.info("=" * 50)
    logger.info("启动 RAG Assistant 服务...")
    logger.info(f"LLM: {BASE_URL} / {LLM_MODEL}")
    logger.info(f"Embedding: Qwen3-Embedding-8B (TEI)")
    logger.info(f"TEI 端点: {TEI_ENDPOINT}")
    logger.info(f"RAG Top-K: {RAG_TOP_K}")
    logger.info("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=8002)
