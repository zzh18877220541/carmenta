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
    title="Full Context Assistant Protocol Server",
    description="长上下文基线助手服务，将全量历史对话加载到 LLM 上下文窗口，符合 MileTalk Assistant Protocol v1.1",
    version="1.0.0",
)

# per-user 全量对话历史（跨会话累积）
_user_history: Dict[str, List[Dict]] = {}
# 会话状态
_sessions: Dict[str, Dict] = {}


@app.get("/health")
async def health():
    """健康检查端点"""
    return {
        "status": "ok",
        "version": "1.0.0",
        "llm_model": LLM_MODEL,
    }


@app.post("/reset")
async def reset(request: ResetRequest):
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

            tool_result_str = execute_tool(tool_name, tool_args, current_time)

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


@app.post("/session/start")
async def session_start(request: SessionRequest):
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


@app.post("/session/end")
async def session_end(request: SessionRequest):
    """会话结束"""
    session_key = f"{request.user_id}:{request.session_id}"
    session_info = _sessions.pop(session_key, {})
    turns = session_info.get("turns", 0)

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
        "assistant_name": "FullContextAssistant",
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
            "full_context": True,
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
    logger.info("启动 Full Context Assistant 服务...")
    logger.info(f"LLM: {BASE_URL} / {LLM_MODEL}")
    logger.info("模式: 全量上下文（无记忆系统）")
    logger.info("=" * 50)

    uvicorn.run(app, host="0.0.0.0", port=8004)
