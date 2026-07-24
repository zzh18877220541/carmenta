# miletalk/assistants/__init__.py
"""
助手抽象层 - 支持多种助手实现的可插拔架构

助手类型：
1. Carmenta (WhiteBox): 自研白盒助手，完全可控可观测
2. GenericAPI: 通用 HTTP API（符合 ASSISTANT_PROTOCOL）
3. Mem0 / RAG / Letta / FullContext: 各类记忆系统基线
"""

from pathlib import Path
from typing import Union, TYPE_CHECKING

if TYPE_CHECKING:
    from miletalk.core.memorytools import MemoryTools
    from miletalk.core.navigationtools import NavigationTools

from miletalk.assistants.registry import AssistantType, get_assistant_spec
from miletalk.assistants.server_launcher import ensure_server_running

_PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _create_protocol_assistant(assistant_type: AssistantType, **kwargs):
    spec = get_assistant_spec(assistant_type)
    merged_kwargs = {
        **spec.build_default_config(),
        **kwargs,
    }
    api_endpoint = merged_kwargs.get("api_endpoint", spec.default_endpoint)

    if spec.env_file_name:
        assistant_dir = _PROJECT_ROOT / "miletalk" / "assistants" / spec.type_name
        server_script = assistant_dir / "server.py"
        env_file = assistant_dir / spec.env_file_name
        if not ensure_server_running(
            name=spec.assistant_name,
            server_script=server_script,
            endpoint=api_endpoint,
            env_file=env_file,
        ):
            raise RuntimeError(
                f"{spec.display_name} 服务器无法启动或连接 ({api_endpoint})。"
                f"请检查 miletalk/assistants/{spec.type_name}/{spec.env_file_name} 配置或手动运行: {spec.startup_command}"
            )

    from miletalk.assistants.generic.adapter import GenericAPIAdapter
    return GenericAPIAdapter(**merged_kwargs)


def create_assistant(
    assistant_type: Union[AssistantType, str],
    **kwargs
) -> "AssistantInterface":
    """
    助手工厂函数
    
    Args:
        assistant_type: 助手类型
        **kwargs: 类型特定的配置参数
            - Carmenta: llm, memory_tools, navigation_tools, enable_skills
            - GenericAPI: api_endpoint, user_id, timeout, assistant_name
            - Mem0: mem0_api_key, llm_base_url, llm_api_key, llm_model, user_id
    
    Returns:
        AssistantInterface 实例
    
    Examples:
        # 创建 Carmenta 助手
        assistant = create_assistant(
            AssistantType.CARMENTA,
            llm=get_llm("deepseek"),
            memory_tools=memory_tools,
            navigation_tools=navigation_tools,
        )
        
        # 创建通用 HTTP API 助手（符合 ASSISTANT_PROTOCOL）
        assistant = create_assistant(
            AssistantType.GENERIC_API,
            api_endpoint="http://localhost:8080",
            assistant_name="my_assistant",
        )
        
        # 创建 Mem0 记忆助手（mem0 + LLM + Function Calling）
        assistant = create_assistant(
            AssistantType.MEM0,
            user_id="eval_user",
            llm_model="gpt-4o-mini",
        )
        
        # 创建 RAG 助手（向量检索增强生成）
        assistant = create_assistant(
            AssistantType.RAG,
            api_endpoint="http://localhost:8002",
            assistant_name="rag",
        )
    """
    from miletalk.assistants.interface import AssistantInterface
    
    if isinstance(assistant_type, str):
        assistant_type = AssistantType(assistant_type)
    
    if assistant_type == AssistantType.CARMENTA:
        from miletalk.assistants.carmenta import CarmentaAssistant
        return CarmentaAssistant(**{"enable_skills": False, **kwargs})

    elif assistant_type == AssistantType.ORACLE:
        from miletalk.assistants.oracle import OracleAssistant
        return OracleAssistant()
    
    elif assistant_type in {
        AssistantType.GENERIC_API,
        AssistantType.MEM0,
        AssistantType.RAG,
        AssistantType.LETTA,
        AssistantType.FULL_CONTEXT,
    }:
        return _create_protocol_assistant(assistant_type, **kwargs)
    
    else:
        raise ValueError(f"Unknown assistant type: {assistant_type}")


# 导出核心类
from miletalk.assistants.interface import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
)

__all__ = [
    "AssistantType",
    "create_assistant",
    "AssistantInterface",
    "AssistantContext",
    "AssistantResponse",
]
