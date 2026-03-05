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
    """从 Letta 响应的 messages 列表中提取工具调用（Letta 内置工具）"""
    tool_calls = []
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
            if pending_calls:
                last_key = list(pending_calls.keys())[-1]
                pending_calls[last_key]["result"] = tool_return

    for call_id, info in pending_calls.items():
        tool_calls.append(info)

    return tool_calls


# ============================================================
# Client-side Tools（将 miletalk 工具注入 Letta Agent）
# ============================================================

_client_tools_cache = None


def get_letta_client_tools():
    """将 miletalk 工具转换为 Letta client_tools schema 格式"""
    global _client_tools_cache
    if _client_tools_cache is not None:
        return _client_tools_cache

    from langchain_core.utils.function_calling import convert_to_openai_function
    from miletalk.core.tools import get_all_tools

    tools = get_all_tools()
    client_tools = []
    for tool in tools:
        try:
            schema = convert_to_openai_function(tool)
            client_tools.append({
                "name": schema["name"],
                "description": schema.get("description", ""),
                "parameters": schema.get("parameters", {}),
            })
        except Exception as e:
            logger.warning(f"工具 {tool.name} 转换失败: {e}")

    logger.info(f"加载了 {len(client_tools)} 个 Letta client tools")
    _client_tools_cache = client_tools
    return client_tools


def execute_tool(name: str, arguments: Dict[str, Any], current_time: datetime = None) -> str:
    """执行 miletalk 工具调用"""
    from miletalk.core.tools import get_tool_by_name, set_current_time

    if current_time:
        set_current_time(current_time)

    tool = get_tool_by_name(name)
    if tool is None:
        return json.dumps({"error": f"{_t('unknown_tool')}: {name}"}, ensure_ascii=False)

    try:
        result = tool.invoke(arguments)
        return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
    except Exception as e:
        logger.error(f"工具执行失败: {name} - {e}")
        return json.dumps({"error": f"{_t('tool_exec_failed')}: {str(e)}"}, ensure_ascii=False)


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
    recent_conversation: Optional[str] = Field(None, description="最近 2 轮对话历史（格式化文本）")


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

    client_tools = get_letta_client_tools()
    tool_calls_log: List[Dict] = []
    all_messages = []  # 累积所有轮次的 Letta 消息
    max_iterations = 5

    try:
        response = client.agents.messages.create(
            agent_id=agent_id,
            messages=[{"role": "user", "content": message_with_time}],
            client_tools=client_tools if client_tools else None,
        )
    except Exception as e:
        logger.error(f"Letta 消息发送失败: {e}")
        return {
            "success": False,
            "response": f"{_t('error_prefix')}{str(e)}",
            "error": str(e),
        }

    # Client-side tool 执行循环：
    # 当 Letta Agent 请求调用 client tool 时，本地执行并送回结果
    for _ in range(max_iterations):
        msgs = response.messages if hasattr(response, "messages") else []
        all_messages.extend(msgs)
        stop_reason = getattr(response, "stop_reason", None)

        if stop_reason != "requires_approval":
            break

        # 收集本轮所有 approval_request_message，批量执行
        approvals = []
        for msg in msgs:
            if getattr(msg, "message_type", None) != "approval_request_message":
                continue
            tc = getattr(msg, "tool_call", None)
            if tc is None:
                continue

            tool_name = getattr(tc, "name", "unknown")
            tool_call_id = getattr(tc, "tool_call_id", None)
            args_str = getattr(tc, "arguments", "{}")
            try:
                tool_args = json.loads(args_str) if isinstance(args_str, str) else (args_str or {})
            except (json.JSONDecodeError, TypeError):
                tool_args = {}

            tool_result_str = execute_tool(tool_name, tool_args, current_time)
            logger.info(f"🔧 [letta] 工具调用: {tool_name}({json.dumps(tool_args, ensure_ascii=False)[:200]}) -> {tool_result_str[:200]}")

            try:
                tool_result_parsed = json.loads(tool_result_str)
            except (json.JSONDecodeError, TypeError):
                tool_result_parsed = tool_result_str

            tool_calls_log.append({
                "name": tool_name,
                "arguments": tool_args,
                "result": tool_result_parsed,
            })

            approvals.append({
                "type": "tool",
                "tool_call_id": tool_call_id,
                "tool_return": tool_result_str,
                "status": "success",
            })

        if not approvals:
            break

        try:
            response = client.agents.messages.create(
                agent_id=agent_id,
                messages=[{"type": "approval", "approvals": approvals}],
                client_tools=client_tools if client_tools else None,
            )
        except Exception as e:
            logger.error(f"Letta approval 送回失败: {e}")
            break

    # 从 Letta 内置工具调用中也收集记录
    builtin_tool_calls = _extract_tool_calls(all_messages)
    tool_calls_log.extend(builtin_tool_calls)

    assistant_text = _extract_assistant_text(all_messages)
    if not assistant_text:
        assistant_text = _t("letta_no_text")

    return {
        "success": True,
        "response": assistant_text,
        "tool_calls": tool_calls_log if tool_calls_log else None,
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
# 记忆快照端点（Bad Case 重放）
# ============================================================

class MemoryImportRequest(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    memories: List[Dict[str, Any]] = Field(..., description="记忆快照数据")


@app.get("/memories/export")
async def memories_export(user_id: str):
    """导出用户 Agent 的全部记忆（core blocks + archival passages）"""
    client = get_letta_client()
    if client is None:
        return {"success": False, "error": "Letta client not initialized"}
    if user_id not in _user_agents:
        return {"success": True, "memories": [], "count": 0}

    agent_id = _user_agents[user_id]
    try:
        blocks_data = []
        for label in ("human", "persona"):
            try:
                block = client.agents.blocks.retrieve(agent_id=agent_id, block_label=label)
                blocks_data.append({"label": label, "value": getattr(block, "value", "")})
            except Exception:
                pass

        passages_data = []
        after_cursor = None
        while True:
            kwargs = {"agent_id": agent_id, "limit": 100, "ascending": True}
            if after_cursor:
                kwargs["after"] = after_cursor
            page = client.agents.passages.list(**kwargs)
            if not page:
                break
            for p in page:
                passages_data.append({
                    "text": getattr(p, "text", ""),
                    "tags": getattr(p, "tags", None),
                    "created_at": str(getattr(p, "created_at", "")),
                })
                after_cursor = getattr(p, "id", None)
            if len(page) < 100:
                break

        snapshot = {"blocks": blocks_data, "passages": passages_data}
        total = len(blocks_data) + len(passages_data)
        logger.info(f"导出用户 {user_id} Agent 记忆: {len(blocks_data)} blocks, {len(passages_data)} passages")
        return {"success": True, "memories": [snapshot], "count": total}
    except Exception as e:
        logger.error(f"导出记忆失败: {e}")
        return {"success": False, "memories": [], "error": str(e)}


@app.post("/memories/import")
async def memories_import(request: MemoryImportRequest):
    """导入记忆快照（删除旧 Agent -> 重建 -> 写入 blocks + passages）"""
    client = get_letta_client()
    if client is None:
        return {"success": False, "error": "Letta client not initialized"}
    if not request.memories:
        return {"success": True, "imported": 0}

    snapshot = request.memories[0]
    try:
        if request.user_id in _user_agents:
            old_agent_id = _user_agents.pop(request.user_id)
            try:
                client.agents.delete(agent_id=old_agent_id)
            except Exception:
                pass

        agent_id = _get_or_create_agent(request.user_id)

        for block_info in snapshot.get("blocks", []):
            label = block_info.get("label")
            value = block_info.get("value", "")
            if label and value:
                try:
                    client.agents.blocks.update(agent_id=agent_id, block_label=label, value=value)
                except Exception as e:
                    logger.warning(f"更新 block {label} 失败: {e}")

        passage_count = 0
        for passage in snapshot.get("passages", []):
            text = passage.get("text", "")
            if not text:
                continue
            try:
                kwargs = {"agent_id": agent_id, "text": text}
                tags = passage.get("tags")
                if tags:
                    kwargs["tags"] = tags
                client.agents.passages.create(**kwargs)
                passage_count += 1
            except Exception as e:
                logger.warning(f"插入 passage 失败: {e}")

        logger.info(f"为用户 {request.user_id} 导入记忆: {len(snapshot.get('blocks', []))} blocks, {passage_count} passages")
        return {"success": True, "imported": passage_count + len(snapshot.get("blocks", []))}
    except Exception as e:
        logger.error(f"导入记忆失败: {e}")
        return {"success": False, "error": str(e)}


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
