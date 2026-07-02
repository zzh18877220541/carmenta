"""
协议服务器公共基础设施。

供 Mem0 / RAG / Letta / FullContext 等本地协议服务器复用：
- 公共请求模型
- health/reset/session/capabilities 路由装配
- 运行时上下文同步
- miletalk 工具 schema 转换与执行
"""

from __future__ import annotations

import inspect
import json
import logging
from datetime import datetime
from typing import Any, Callable, Dict, Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., description="用户消息文本")
    user_id: str = Field(..., description="用户唯一标识")
    session_id: Optional[str] = Field(None, description="会话标识")
    current_time: str = Field(..., description="ISO 8601 格式的模拟时间")
    current_location: Optional[Dict[str, Any]] = Field(
        None,
        description="当前位置 {name, coordinates: [lng, lat]}",
    )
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


_TOOLS_CACHE: Optional[list[dict[str, Any]]] = None


def get_openai_tools(logger: Optional[logging.Logger] = None) -> list[dict[str, Any]]:
    global _TOOLS_CACHE
    if _TOOLS_CACHE is not None:
        return _TOOLS_CACHE

    try:
        from langchain_core.utils.function_calling import convert_to_openai_function
        from miletalk.environment.tools.catalog import get_all_tools

        tools = get_all_tools()
        openai_tools = []
        for tool in tools:
            try:
                openai_func = convert_to_openai_function(tool)
                openai_tools.append({"type": "function", "function": openai_func})
            except Exception as exc:
                if logger:
                    logger.warning(f"工具 {tool.name} 转换失败: {exc}")

        if logger:
            logger.info(f"加载了 {len(openai_tools)} 个工具")
        _TOOLS_CACHE = openai_tools
        return openai_tools
    except ImportError as exc:
        if logger:
            logger.warning(f"无法加载 miletalk 工具: {exc}")
        return []


def execute_miletalk_tool(
    name: str,
    arguments: Dict[str, Any],
    current_time: Optional[datetime] = None,
    *,
    logger: Optional[logging.Logger] = None,
    unknown_tool_message: Optional[str] = None,
    tool_exec_failed_message: Optional[str] = None,
) -> str:
    from miletalk.environment.tools.catalog import get_tool_by_name, set_current_time

    if current_time:
        set_current_time(current_time)

    tool = get_tool_by_name(name)
    if tool is None:
        return json.dumps(
            {"error": unknown_tool_message or f"未知工具: {name}"},
            ensure_ascii=False,
        )

    try:
        result = tool.invoke(arguments)
        return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
    except Exception as exc:
        if logger:
            logger.error(f"工具执行失败: {name} - {exc}")
        if tool_exec_failed_message:
            if "{error}" in tool_exec_failed_message:
                error_message = tool_exec_failed_message.format(error=str(exc))
            else:
                error_message = f"{tool_exec_failed_message}{str(exc)}"
        else:
            error_message = f"工具执行失败: {str(exc)}"
        return json.dumps(
            {"error": error_message},
            ensure_ascii=False,
        )


def sync_runtime_context(
    *,
    current_time: datetime,
    user_city: Optional[str] = None,
    scenario_description: Optional[str] = None,
    recent_conversation: Optional[str] = None,
    current_location: Optional[Dict[str, Any]] = None,
    logger: Optional[logging.Logger] = None,
    unknown_city_label: str = "未知",
    current_location_label: str = "当前位置",
) -> None:
    try:
        from miletalk.environment.tools.catalog import (
            get_navigation_tools,
            set_current_time,
            set_navigation_tools,
            set_recent_conversation,
            set_world_context,
        )

        set_current_time(current_time)
        set_world_context(
            user_city=user_city or unknown_city_label,
            scenario_description=scenario_description or "",
        )
        set_recent_conversation(recent_conversation or "")

        if current_location:
            from miletalk.environment.state.navigation_state import (
                is_navigation_initialized,
                set_stage_locations,
            )
            from miletalk.core.models import Location

            coords = current_location.get("coordinates")
            name = current_location.get("name", current_location_label)
            if coords and len(coords) >= 2:
                loc = Location(type="origin", name=name, coordinates=tuple(coords[:2]))
                if not is_navigation_initialized():
                    set_stage_locations([loc])

        from miletalk.core.navigationtools import NavigationTools

        if get_navigation_tools() is None:
            set_navigation_tools(NavigationTools())
        else:
            get_navigation_tools().load_records()
    except Exception as exc:
        if logger:
            logger.warning(f"同步跨进程状态失败: {exc}")


def build_capabilities_payload(
    *,
    assistant_name: str,
    assistant_version: str,
    features: Optional[Dict[str, Any]] = None,
    text_field: str = "response",
    tool_calls_enabled: bool = True,
    tool_calls_field: str = "tool_calls",
    tool_name_field: str = "name",
    tool_args_fields: Optional[list[str]] = None,
    tool_result_field: str = "result",
    tool_name_mapping: Optional[Dict[str, str]] = None,
    memory_operations_enabled: bool = False,
    memory_operations_field: str = "memory_operations",
) -> Dict[str, Any]:
    return {
        "protocol_version": "1.1",
        "assistant_name": assistant_name,
        "assistant_version": assistant_version,
        "response_format": {
            "text_field": text_field,
            "tool_calls": {
                "enabled": tool_calls_enabled,
                "field": tool_calls_field,
                "structure": {
                    "name_field": tool_name_field,
                    "args_fields": tool_args_fields or ["arguments"],
                    "result_field": tool_result_field,
                },
                "name_mapping": tool_name_mapping or {},
            },
            "memory_operations": {
                "enabled": memory_operations_enabled,
                "field": memory_operations_field,
            },
        },
        "features": features or {},
    }


async def _call_handler(handler: Callable, *args):
    result = handler(*args)
    if inspect.isawaitable(result):
        return await result
    return result


def register_common_protocol_routes(
    app: FastAPI,
    *,
    health_handler: Callable[[], Any],
    reset_handler: Callable[[ResetRequest], Any],
    session_start_handler: Optional[Callable[[SessionRequest], Any]] = None,
    session_end_handler: Optional[Callable[[SessionRequest], Any]] = None,
    capabilities_handler: Optional[Callable[[], Any]] = None,
) -> None:
    @app.get("/health")
    async def health():
        return await _call_handler(health_handler)

    @app.post("/reset")
    async def reset(request: ResetRequest):
        return await _call_handler(reset_handler, request)

    if session_start_handler is not None:
        @app.post("/session/start")
        async def session_start(request: SessionRequest):
            return await _call_handler(session_start_handler, request)

    if session_end_handler is not None:
        @app.post("/session/end")
        async def session_end(request: SessionRequest):
            return await _call_handler(session_end_handler, request)

    if capabilities_handler is not None:
        @app.get("/capabilities")
        async def capabilities():
            return await _call_handler(capabilities_handler)
