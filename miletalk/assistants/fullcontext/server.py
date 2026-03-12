"""
Full Context 协议兼容服务器 - 长上下文基线助手

符合 ASSISTANT_PROTOCOL.md v1.1 协议的 HTTP 服务器。
不使用任何外部记忆/检索系统，将所有跨会话历史对话完整加载到
单个大模型的上下文窗口中。

依赖：pip install openai fastapi uvicorn

端口：8004

启动：python -m miletalk.assistants.fullcontext.server
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List

from fastapi import FastAPI, HTTPException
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

BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1")
API_KEY = os.getenv("API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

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
# FastAPI 应用
# ============================================================

app = FastAPI(
    title="Full Context Assistant Protocol Server",
    description="长上下文基线助手服务，将全量历史对话加载到 LLM 上下文窗口，符合 MileTalk Assistant Protocol v1.1",
    version="1.0.0",
)

# per-user 全量对话历史（跨会话累积）
_user_history: Dict[str, List[Dict]] = {}
# 会话状态
_sessions: Dict[str, Dict] = {}


def _health():
    """健康检查端点"""
    return {
        "status": "ok",
        "version": "1.0.0",
        "llm_model": LLM_MODEL,
    }


def _reset(request: ResetRequest):
    """重置用户数据"""
    user_id = request.user_id

    if request.target in ["all", "memory", "conversation"]:
        if user_id in _user_history:
            count = len(_user_history[user_id])
            _user_history[user_id] = []
            logger.info(f"已清空用户 {user_id} 的全量历史 ({count} 条消息)")

    if request.target in ["all", "conversation"]:
        session_keys = [k for k in _sessions if k.startswith(user_id)]
        for k in session_keys:
            del _sessions[k]

    return {"success": True, "message": f"User {user_id} data has been reset"}


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    核心对话接口 - 全量上下文

    将用户所有跨会话的历史对话 + 当前消息一起发给 LLM，
    不使用任何记忆检索或向量搜索。
    """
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

    user_id = request.user_id

    # 初始化用户历史
    if user_id not in _user_history:
        _user_history[user_id] = []

    # 1. 构建系统提示词（从文件加载）
    from miletalk.configs.paths import get_prompts_dir
    prompt_path = get_prompts_dir("FullContext") / "fullcontext_system.md"
    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()
    system_prompt = system_prompt.replace("{current_time}", current_time.strftime("%Y-%m-%d %H:%M:%S"))

    # 2. 构建消息：system prompt + 全量历史 + 当前用户消息
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(_user_history[user_id])
    messages.append({"role": "user", "content": request.message})

    # 3. LLM 调用 + Function Calling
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

        if not assistant_message.tool_calls:
            break

        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            try:
                tool_args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                tool_args = {}

            tool_result_str = execute_miletalk_tool(
                tool_name,
                tool_args,
                current_time,
                logger=logger,
                unknown_tool_message=f"{_t('unknown_tool')}: {tool_name}",
                tool_exec_failed_message=f"{_t('tool_exec_failed')}: ",
            )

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

    # 4. 提取最终回复
    final_response = assistant_message.content or ""

    # 5. 将本轮对话追加到用户全量历史（跨会话累积）
    _user_history[user_id].append({"role": "user", "content": request.message})
    _user_history[user_id].append({"role": "assistant", "content": final_response})

    history_size = len(_user_history[user_id])
    logger.info(f"用户 {user_id} 全量历史: {history_size} 条消息 ({history_size // 2} 轮)")

    return {
        "success": True,
        "response": final_response,
        "tool_calls": tool_calls_log if tool_calls_log else None,
    }


def _session_start(request: SessionRequest):
    """会话开始 - 在全量历史中插入会话分隔标记"""
    session_key = f"{request.user_id}:{request.session_id}"
    _sessions[session_key] = {
        "start_time": request.current_time or datetime.now().isoformat(),
        "turns": 0
    }

    if request.user_id not in _user_history:
        _user_history[request.user_id] = []

    # 在历史中插入会话边界标记
    if _user_history[request.user_id]:
        time_str = request.current_time or datetime.now().isoformat()
        _user_history[request.user_id].append({
            "role": "system",
            "content": f"--- {_t('session_summary', turns=0)} | {time_str} ---"
        })

    logger.info(f"会话开始: {session_key}")
    return {"success": True, "session_id": request.session_id}


def _session_end(request: SessionRequest):
    """会话结束"""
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
        assistant_name="FullContextAssistant",
        assistant_version="1.0.0",
        features={
            "time_injection": True,
            "session_management": True,
            "full_context": True,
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
# 启动入口
# ============================================================

if __name__ == "__main__":
    import uvicorn

    if not API_KEY:
        logger.warning("API_KEY 未设置，LLM 调用可能失败")

    logger.info("=" * 50)
    logger.info("启动 Full Context Assistant 服务...")
    logger.info(f"LLM: {BASE_URL} / {LLM_MODEL}")
    logger.info("模式: 全量上下文（无记忆系统）")
    logger.info("=" * 50)

    uvicorn.run(app, host="0.0.0.0", port=8004)
