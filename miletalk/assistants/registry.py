"""
助手注册表。

集中维护 assistant 类型、默认配置与自动启动信息，避免枚举、CLI、配置和工厂函数各写一份。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


@dataclass(frozen=True)
class AssistantSpec:
    enum_name: str
    type_name: str
    display_name: str
    assistant_name: str
    default_endpoint: Optional[str] = None
    default_user_id: Optional[str] = None
    default_timeout: Optional[float] = None
    env_file_name: Optional[str] = None
    startup_command: Optional[str] = None
    cli_visible: bool = True

    @property
    def supports_remote_protocol(self) -> bool:
        return self.default_endpoint is not None

    def build_default_config(self) -> dict:
        if not self.supports_remote_protocol:
            return {}
        return {
            "api_endpoint": self.default_endpoint,
            "user_id": self.default_user_id,
            "timeout": self.default_timeout,
            "assistant_name": self.assistant_name,
        }


ASSISTANT_SPECS = (
    AssistantSpec(
        enum_name="CARMENTA",
        type_name="carmenta",
        display_name="Carmenta",
        assistant_name="carmenta",
        cli_visible=True,
    ),
    AssistantSpec(
        enum_name="ORACLE",
        type_name="oracle",
        display_name="Oracle",
        assistant_name="oracle",
        cli_visible=True,
    ),
    AssistantSpec(
        enum_name="GENERIC_API",
        type_name="generic_api",
        display_name="Generic API",
        assistant_name="generic",
        default_endpoint="http://localhost:8080",
        default_user_id="eval_user",
        default_timeout=60.0,
        cli_visible=True,
    ),
    AssistantSpec(
        enum_name="MEM0",
        type_name="mem0",
        display_name="Mem0",
        assistant_name="mem0",
        default_endpoint="http://localhost:8001",
        default_user_id="eval_user",
        default_timeout=60.0,
        env_file_name=".env",
        startup_command="python miletalk/assistants/mem0/server.py",
        cli_visible=True,
    ),
    AssistantSpec(
        enum_name="RAG",
        type_name="rag",
        display_name="RAG",
        assistant_name="rag",
        default_endpoint="http://localhost:8002",
        default_user_id="eval_user",
        default_timeout=60.0,
        env_file_name=".env",
        startup_command="python miletalk/assistants/rag/server.py",
        cli_visible=True,
    ),
    AssistantSpec(
        enum_name="LETTA",
        type_name="letta",
        display_name="Letta",
        assistant_name="letta",
        default_endpoint="http://localhost:8003",
        default_user_id="eval_user",
        default_timeout=120.0,
        env_file_name=".env",
        startup_command="python miletalk/assistants/letta/server.py",
        cli_visible=True,
    ),
    AssistantSpec(
        enum_name="FULL_CONTEXT",
        type_name="fullcontext",
        display_name="Full Context",
        assistant_name="fullcontext",
        default_endpoint="http://localhost:8004",
        default_user_id="eval_user",
        default_timeout=120.0,
        env_file_name=".env",
        startup_command="python miletalk/assistants/fullcontext/server.py",
        cli_visible=True,
    ),
)


AssistantType = Enum(
    "AssistantType",
    {spec.enum_name: spec.type_name for spec in ASSISTANT_SPECS},
    type=str,
)
AssistantType.__doc__ = "助手类型枚举"


ASSISTANT_SPEC_BY_TYPE = {
    spec.type_name: spec for spec in ASSISTANT_SPECS
}


def get_assistant_spec(assistant_type: AssistantType | str) -> AssistantSpec:
    type_name = assistant_type.value if isinstance(assistant_type, Enum) else str(assistant_type)
    try:
        return ASSISTANT_SPEC_BY_TYPE[type_name]
    except KeyError as exc:
        raise ValueError(f"Unknown assistant type: {type_name}") from exc


def get_registered_assistant_types(*, cli_only: bool = False) -> list[str]:
    return [
        spec.type_name
        for spec in ASSISTANT_SPECS
        if not cli_only or spec.cli_visible
    ]
