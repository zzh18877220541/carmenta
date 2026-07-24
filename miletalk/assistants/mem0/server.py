"""
Mem0 协议兼容服务器 - 最小侵入实现

符合 ASSISTANT_PROTOCOL.md v1.1 协议的 HTTP 服务器。
使用 mem0 作为记忆层，OpenAI-compatible API 作为 LLM。

依赖：pip install mem0ai openai fastapi uvicorn

启动：python server.py
或者：uvicorn server:app --host 0.0.0.0 --port 8001
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from miletalk.assistants.protocol_server import (
    ChatRequest,
    ResetRequest,
    SessionRequest,
    build_capabilities_payload,
    execute_miletalk_tool,
    get_openai_tools,
    register_common_protocol_routes,
    sync_runtime_context,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _t(key: str, **kwargs):
    """Lazy-import i18n helper to avoid circular import at module load."""
    from miletalk.i18n import t
    return t(key, **kwargs)

# ============================================================
# 配置
# ============================================================

MEM0_API_KEY = os.getenv("MEM0_API_KEY")
LLM_BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1")
LLM_API_KEY = os.getenv("API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

# ============================================================
# 客户端初始化（延迟加载）
# ============================================================

_mem0_client = None
_mem0_init_error: Optional[str] = None
_llm_client = None


def get_mem0_client():
    """延迟初始化 mem0 客户端"""
    global _mem0_client, _mem0_init_error
    if _mem0_client is None and MEM0_API_KEY:
        try:
            from mem0 import MemoryClient
            _mem0_client = MemoryClient(api_key=MEM0_API_KEY)
            _mem0_init_error = None
            logger.info("Mem0 客户端初始化成功")
        except Exception as exc:
            _mem0_init_error = f"{type(exc).__name__}: {exc}"
            logger.error(f"Mem0 客户端初始化失败: {_mem0_init_error}")
    return _mem0_client


def get_mem0_status() -> Dict[str, Any]:
    client = get_mem0_client() if MEM0_API_KEY else None
    return {
        "enabled": bool(MEM0_API_KEY),
        "available": client is not None,
        "error": _mem0_init_error,
    }


def get_llm_client():
    """延迟初始化 LLM 客户端"""
    global _llm_client
    if _llm_client is None:
        from openai import OpenAI
        _llm_client = OpenAI(base_url=LLM_BASE_URL, api_key=LLM_API_KEY)
        logger.info(f"LLM 客户端初始化成功: {LLM_BASE_URL}")
    return _llm_client


# ============================================================
# FastAPI 应用
# ============================================================

app = FastAPI(
    title="Mem0 Assistant Protocol Server",
    description="符合 MileTalk Assistant Protocol v1.1 的 Mem0 助手服务",
    version="1.0.0",
)

# 会话状态（简单内存存储）
_sessions: Dict[str, Dict] = {}


def _build_llm_messages(
    *,
    system_prompt: str,
    user_message: str,
    recent_conversation: Optional[str] = None,
) -> List[Dict[str, str]]:
    messages = [{"role": "system", "content": system_prompt}]
    if recent_conversation:
        messages.append({
            "role": "user",
            "content": f"<turns>\n{recent_conversation}\n</turns>",
        })
    messages.append({"role": "user", "content": user_message})
    return messages


def _health():
    """健康检查端点"""
    mem0_status = get_mem0_status()
    return {
        "status": "ok",
        "version": "1.0.0",
        "memory_enabled": mem0_status["enabled"],
        "memory_available": mem0_status["available"],
        "memory_error": mem0_status["error"],
        "llm_configured": bool(LLM_API_KEY),
    }


def _reset(request: ResetRequest):
    """重置用户数据"""
    mem0 = get_mem0_client()
    errors = []
    
    if request.target in ["all", "memory"]:
        if not mem0:
            errors.append(_mem0_init_error or "mem0 client not initialized")
        else:
            try:
                mem0.delete_all(user_id=request.user_id)
                logger.info(f"已重置用户 {request.user_id} 的记忆")
            except Exception as e:
                logger.warning(f"重置记忆失败: {e}")
                errors.append(str(e))
    
    if request.target in ["all", "conversation"]:
        # 清理会话状态
        keys_to_delete = [k for k in _sessions if k.startswith(request.user_id)]
        for k in keys_to_delete:
            del _sessions[k]
    
    return {
        "success": not errors,
        "message": f"User {request.user_id} data has been reset" if not errors else "Reset incomplete",
        "errors": errors,
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    """核心对话接口"""
    try:
        current_time = datetime.fromisoformat(request.current_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid current_time format")
    
    sync_runtime_context(
        current_time=current_time,
        user_city=request.user_city,
        scenario_description=request.scenario_description,
        recent_conversation=request.recent_conversation,
        current_location=request.current_location,
        logger=logger,
        unknown_city_label=_t("unknown"),
        current_location_label=_t("current_location"),
    )
    
    mem0 = get_mem0_client()
    llm = get_llm_client()
    
    # 1. 检索相关记忆
    memories = []
    memory_status = "disabled" if not mem0 else "ok"
    memory_errors = []
    if mem0:
        try:
            result = mem0.search(request.message, filters={"user_id": request.user_id}, limit=5)
            memories = result.get("results", []) if isinstance(result, dict) else result
            logger.info(f"检索到 {len(memories)} 条记忆")
        except Exception as e:
            logger.warning(f"记忆检索失败: {e}")
            memory_status = "search_failed"
            memory_errors.append(str(e))
    
    # 2. 构建系统提示
    memory_text = "\n".join([f"- {m.get('memory', '')}" for m in memories]) if memories else _t("no_memory")
    
    from miletalk.configs.paths import get_prompts_dir
    prompt_path = get_prompts_dir("Mem0") / "mem0_system.md"
    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()
    system_prompt = system_prompt.replace("{current_time}", current_time.strftime("%Y-%m-%d %H:%M:%S"))
    system_prompt = system_prompt.replace("{memory_text}", memory_text)

    # 3. LLM 调用 + Function Calling
    messages = _build_llm_messages(
        system_prompt=system_prompt,
        user_message=request.message,
        recent_conversation=request.recent_conversation,
    )
    
    tool_calls_log = []
    max_iterations = 5
    
    for _ in range(max_iterations):
        try:
            response = llm.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                tools=get_openai_tools(logger) or None,
                tool_choice="auto" if get_openai_tools(logger) else None,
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
            
            # 执行工具（传入当前时间上下文）
            tool_result_str = execute_miletalk_tool(
                tool_name,
                tool_args,
                current_time,
                logger=logger,
                unknown_tool_message=f"{_t('unknown_tool')}: {tool_name}",
                tool_exec_failed_message=f"{_t('tool_exec_failed')}: ",
            )
            
            # 尝试解析为 dict 用于记录
            try:
                tool_result = json.loads(tool_result_str)
            except json.JSONDecodeError:
                tool_result = tool_result_str
            
            # 记录工具调用
            tool_calls_log.append({
                "name": tool_name,
                "arguments": tool_args,
                "result": tool_result
            })
            
            logger.info(f"工具调用: {tool_name}({tool_args}) -> {tool_result_str[:200]}")
            
            # 添加工具结果到消息
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result_str
            })
    
    # 4. 提取最终回复
    final_response = assistant_message.content or ""
    
    # 5. 保存对话到记忆
    if mem0 and final_response:
        try:
            mem0.add(
                [
                    {"role": "user", "content": request.message},
                    {"role": "assistant", "content": final_response}
                ],
                user_id=request.user_id
            )
        except Exception as e:
            logger.warning(f"保存记忆失败: {e}")
            memory_status = "add_failed" if memory_status == "ok" else memory_status
            memory_errors.append(str(e))
    
    return {
        "success": True,
        "response": final_response,
        "tool_calls": tool_calls_log if tool_calls_log else None,
        "metadata": {
            "memory_backend": "mem0",
            "memory_status": memory_status,
            "memory_count": len(memories),
            "memory_errors": memory_errors,
        },
    }


def _session_start(request: SessionRequest):
    """会话开始（用户上车）"""
    session_key = f"{request.user_id}:{request.session_id}"
    _sessions[session_key] = {
        "start_time": request.current_time,
        "turns": 0
    }
    logger.info(f"会话开始: {session_key}")
    return {"success": True, "session_id": request.session_id}


def _session_end(request: SessionRequest):
    """会话结束（用户下车）"""
    session_key = f"{request.user_id}:{request.session_id}"
    session_info = _sessions.pop(session_key, {})
    turns = session_info.get("turns", 0)
    logger.info(f"会话结束: {session_key}, 共 {turns} 轮对话")
    return {
        "success": True,
        "session_summary": _t("session_summary", turns=turns)
    }


def _capabilities():
    """能力声明端点"""
    return build_capabilities_payload(
        assistant_name="Mem0Assistant",
        assistant_version="1.0.0",
        features={
            "time_injection": True,
            "session_management": True,
            "memory": {
                "backend": "mem0",
                "enabled": bool(MEM0_API_KEY),
                "available": get_mem0_status()["available"],
                "error": get_mem0_status()["error"],
                "operations_visible": False,
            },
        },
        memory_operations_enabled=False,
    )


register_common_protocol_routes(
    app,
    health_handler=_health,
    reset_handler=_reset,
    session_start_handler=_session_start,
    session_end_handler=_session_end,
    capabilities_handler=_capabilities,
)


# ============================================================
# 记忆快照端点（Bad Case 重放）
# ============================================================

class MemoryImportRequest(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    memories: List[Dict[str, Any]] = Field(..., description="要导入的记忆列表")


@app.get("/memories/export")
async def memories_export(user_id: str):
    """导出用户全部记忆（用于 Bad Case 重放快照）"""
    mem0 = get_mem0_client()
    if not mem0:
        return {"success": False, "memories": [], "error": "mem0 client not initialized"}

    try:
        result = mem0.get_all(filters={"user_id": user_id})
        memories = result.get("results", []) if isinstance(result, dict) else (result if isinstance(result, list) else [])
        logger.info(f"导出用户 {user_id} 的 {len(memories)} 条记忆")
        return {"success": True, "memories": memories, "count": len(memories)}
    except Exception as e:
        logger.error(f"导出记忆失败: {e}")
        return {"success": False, "memories": [], "error": str(e)}


@app.post("/memories/import")
async def memories_import(request: MemoryImportRequest):
    """导入记忆快照（先清空再逐条写入，使用 infer=False 跳过推理，导入前去重）"""
    mem0 = get_mem0_client()
    if not mem0:
        return {"success": False, "error": "mem0 client not initialized"}

    try:
        mem0.delete_all(user_id=request.user_id)
        logger.info(f"已清空用户 {request.user_id} 的记忆")

        seen_texts: set = set()
        imported = 0
        skipped = 0
        for mem in request.memories:
            text = mem.get("memory", "").strip()
            if not text:
                continue
            if text in seen_texts:
                skipped += 1
                continue
            seen_texts.add(text)
            mem0.add(
                [{"role": "user", "content": text}],
                user_id=request.user_id,
                infer=False,
            )
            imported += 1

        logger.info(f"为用户 {request.user_id} 导入了 {imported} 条记忆 (去重跳过 {skipped} 条)")
        return {"success": True, "imported": imported, "skipped_duplicates": skipped}
    except Exception as e:
        logger.error(f"导入记忆失败: {e}")
        return {"success": False, "error": str(e)}


# ============================================================
# 启动入口
# ============================================================

if __name__ == "__main__":
    import uvicorn
    
    # 检查配置
    if not LLM_API_KEY:
        logger.warning("API_KEY 未设置，LLM 调用可能失败")
    if not MEM0_API_KEY:
        logger.warning("MEM0_API_KEY 未设置，记忆功能将不可用")
    
    logger.info(f"启动 Mem0 Assistant 服务...")
    logger.info(f"LLM: {LLM_BASE_URL} / {LLM_MODEL}")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)
