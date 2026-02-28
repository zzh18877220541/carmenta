"""
Letta 协议兼容服务器 - 基于 Letta (MemGPT) 的有状态记忆助手

符合 ASSISTANT_PROTOCOL.md v1.1 协议的 HTTP 服务器。
使用 Letta Cloud API 作为记忆层和推理引擎。

依赖：pip install letta-client fastapi uvicorn

启动：python server.py
或者：uvicorn server:app --host 0.0.0.0 --port 8003

环境变量（通过 .env.letta 配置）：
- LETTA_API_KEY: Letta Cloud API Key（必需）
- LETTA_MODEL: Letta 使用的模型（默认 openai/gpt-4o-mini）
- LETTA_BASE_URL: Letta 自托管地址（可选，默认使用 Cloud）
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

LETTA_API_KEY = os.getenv("LETTA_API_KEY")
LETTA_MODEL = os.getenv("LETTA_MODEL", "openai/gpt-4o-mini")
LETTA_BASE_URL = os.getenv("LETTA_BASE_URL")  # None = 使用 Cloud

# ============================================================
# Letta 客户端（延迟加载）
# ============================================================

_letta_client = None


def get_letta_client():
    """延迟初始化 Letta 客户端"""
    global _letta_client
    if _letta_client is None and LETTA_API_KEY:
        from letta_client import Letta
        kwargs = {"api_key": LETTA_API_KEY}
        if LETTA_BASE_URL:
            kwargs["base_url"] = LETTA_BASE_URL
        _letta_client = Letta(**kwargs)
        logger.info(f"Letta 客户端初始化成功 (model={LETTA_MODEL})")
    return _letta_client


# ============================================================
# Agent 管理 - 每个 user_id 对应一个 Letta Agent
# ============================================================

# {user_id: agent_id}
_user_agents: Dict[str, str] = {}


def _get_or_create_agent(user_id: str) -> str:
    """获取或为用户创建 Letta Agent，返回 agent_id"""
    if user_id in _user_agents:
        return _user_agents[user_id]

    client = get_letta_client()
    if client is None:
        raise RuntimeError("Letta 客户端未初始化（检查 LETTA_API_KEY）")

    # 加载 persona 提示词
    from miletalk.configs.paths import get_prompts_dir
    persona_path = get_prompts_dir("Letta") / "letta_persona.md"
    with open(persona_path, "r", encoding="utf-8") as f:
        persona_text = f.read().strip()

    agent_state = client.agents.create(
        model=LETTA_MODEL,
        embedding="openai/text-embedding-3-small",
        memory_blocks=[
            {
                "label": "human",
                "value": _t("letta_human_block", user_id=user_id),
            },
            {
                "label": "persona",
                "value": persona_text,
            },
        ],
    )
    agent_id = agent_state.id
    _user_agents[user_id] = agent_id
    logger.info(f"为用户 {user_id} 创建了 Letta Agent: {agent_id}")
    return agent_id


def _extract_assistant_text(messages) -> str:
    """从 Letta 响应的 messages 列表中提取助手文本"""
    texts = []
    for msg in messages:
        msg_type = getattr(msg, "message_type", None)
        if msg_type == "assistant_message":
            content = getattr(msg, "content", None)
            if content:
                texts.append(content)
    return "\n".join(texts) if texts else ""


def _extract_tool_calls(messages) -> List[Dict]:
    """从 Letta 响应的 messages 列表中提取工具调用"""
    tool_calls = []
    # 收集 tool_call 和 tool_return 配对
    pending_calls = {}
    for msg in messages:
        msg_type = getattr(msg, "message_type", None)
        if msg_type == "tool_call_message":
            tc = getattr(msg, "tool_call", None)
            if tc:
                call_id = getattr(tc, "id", None) or str(len(pending_calls))
                name = getattr(tc, "name", "unknown")
                args_str = getattr(tc, "arguments", "{}")
                try:
                    args = json.loads(args_str) if isinstance(args_str, str) else args_str
                except (json.JSONDecodeError, TypeError):
                    args = {"raw": str(args_str)}
                pending_calls[call_id] = {"name": name, "arguments": args}
        elif msg_type == "tool_return_message":
            tool_return = getattr(msg, "tool_return", "")
            # 尝试匹配最近的 pending call
            if pending_calls:
                last_key = list(pending_calls.keys())[-1]
                pending_calls[last_key]["result"] = tool_return

    for call_id, info in pending_calls.items():
        tool_calls.append(info)

    return tool_calls


# ============================================================
# 请求/响应模型 (ASSISTANT_PROTOCOL v1.1)
# ============================================================

class ChatRequest(BaseModel):
    message: str = Field(..., description="用户消息文本")
    user_id: str = Field(..., description="用户唯一标识")
    session_id: Optional[str] = Field(None, description="会话标识")
    current_time: str = Field(..., description="ISO 8601 格式的模拟时间")
    current_location: Optional[Dict[str, Any]] = Field(None, description="当前位置 {name, coordinates: [lng, lat]}")
    user_city: Optional[str] = Field(None, description="用户所在城市")
    scenario_description: Optional[str] = Field(None, description="当前驾驶场景描述")


class ResetRequest(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    target: str = Field("all", description="重置目标: all, memory, conversation")


class SessionRequest(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    session_id: str = Field(..., description="会话 ID")
    current_time: str = Field(..., description="ISO 8601 格式的模拟时间")


# ============================================================
# FastAPI 应用
# ============================================================

app = FastAPI(
    title="Letta Assistant Protocol Server",
    description="符合 MileTalk Assistant Protocol v1.1 的 Letta 助手服务",
    version="1.0.0",
)


@app.get("/health")
async def health():
    """健康检查端点"""
    return {"status": "ok", "version": "1.0.0"}


@app.post("/reset")
async def reset(request: ResetRequest):
    """重置用户数据 - 删除用户的 Letta Agent"""
    client = get_letta_client()

    if request.user_id in _user_agents:
        agent_id = _user_agents.pop(request.user_id)
        if client:
            try:
                client.agents.delete(agent_id=agent_id)
                logger.info(f"已删除用户 {request.user_id} 的 Agent: {agent_id}")
            except Exception as e:
                logger.warning(f"删除 Agent 失败: {e}")

    return {"success": True, "message": f"User {request.user_id} data has been reset"}


@app.post("/chat")
async def chat(request: ChatRequest):
    """核心对话接口"""
    try:
        current_time = datetime.fromisoformat(request.current_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid current_time format")

    # ===== 同步跨进程状态（pipeline 进程 → server 子进程） =====
    try:
        from miletalk.core.tools import set_current_time, set_world_context, set_navigation_tools, get_navigation_tools
        
        set_current_time(current_time)
        set_world_context(
            user_city=request.user_city or _t("unknown"),
            scenario_description=request.scenario_description or "",
        )
        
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

    client = get_letta_client()
    if client is None:
        return {
            "success": False,
            "response": "Letta client not initialized, check LETTA_API_KEY",
            "error": "client_not_initialized",
        }

    # 获取或创建 Agent
    try:
        agent_id = _get_or_create_agent(request.user_id)
    except Exception as e:
        logger.error(f"创建 Agent 失败: {e}")
        return {
            "success": False,
            "response": f"Failed to create Agent: {str(e)}",
            "error": str(e),
        }

    # 发送消息（附带时间上下文）
    message_with_time = f"[{_t('letta_time_prefix')}: {current_time.strftime('%Y-%m-%d %H:%M:%S')}]\n{request.message}"

    try:
        response = client.agents.messages.create(
            agent_id=agent_id,
            messages=[{"role": "user", "content": message_with_time}],
        )
    except Exception as e:
        logger.error(f"Letta 消息发送失败: {e}")
        return {
            "success": False,
            "response": f"{_t('error_prefix')}{str(e)}",
            "error": str(e),
        }

    # 解析响应
    msgs = response.messages if hasattr(response, "messages") else []
    assistant_text = _extract_assistant_text(msgs)
    tool_calls = _extract_tool_calls(msgs)

    if not assistant_text:
        assistant_text = _t("letta_no_text")

    return {
        "success": True,
        "response": assistant_text,
        "tool_calls": tool_calls if tool_calls else None,
    }


@app.post("/session/start")
async def session_start(request: SessionRequest):
    """会话开始"""
    logger.info(f"会话开始: {request.user_id}:{request.session_id}")
    return {"success": True, "session_id": request.session_id}


@app.post("/session/end")
async def session_end(request: SessionRequest):
    """会话结束"""
    logger.info(f"会话结束: {request.user_id}:{request.session_id}")
    return {"success": True, "session_summary": _t("letta_session_end")}


@app.get("/capabilities")
async def capabilities():
    """能力声明端点"""
    return {
        "protocol_version": "1.1",
        "assistant_name": "LettaAssistant",
        "assistant_version": "1.0.0",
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
            "memory_operations": {
                "enabled": False,  # Letta 内部管理记忆
            },
        },
        "features": {
            "time_injection": True,
            "session_management": True,
        },
    }


# ============================================================
# 启动入口
# ============================================================

if __name__ == "__main__":
    import uvicorn

    if not LETTA_API_KEY:
        logger.warning("LETTA_API_KEY 未设置，Letta 功能将不可用")

    logger.info("=" * 50)
    logger.info("启动 Letta Assistant 服务...")
    logger.info(f"Model: {LETTA_MODEL}")
    if LETTA_BASE_URL:
        logger.info(f"Base URL: {LETTA_BASE_URL}")
    else:
        logger.info("使用 Letta Cloud")
    logger.info("=" * 50)

    uvicorn.run(app, host="0.0.0.0", port=8003)
