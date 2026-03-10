# miletalk/assistants/__init__.py
"""
助手抽象层 - 支持多种助手实现的可插拔架构

助手类型：
1. Carmenta (WhiteBox): 自研白盒助手，完全可控可观测
2. GenericAPI: 通用 HTTP API（符合 ASSISTANT_PROTOCOL）
3. Mem0 / RAG / Letta / FullContext: 各类记忆系统基线
"""

from enum import Enum
from typing import Union, Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from miletalk.core.memorytools import MemoryTools
    from miletalk.core.navigationtools import NavigationTools


class AssistantType(Enum):
    """助手类型枚举"""
    CARMENTA = "carmenta"           # 自研白盒助手
    GENERIC_API = "generic_api"     # 通用 HTTP API（符合 ASSISTANT_PROTOCOL）
    MEM0 = "mem0"                   # Mem0 记忆助手（mem0 + LLM + Function Calling）
    RAG = "rag"                     # RAG 助手（向量检索增强生成）
    LETTA = "letta"                 # Letta (MemGPT) 有状态记忆助手
    FULL_CONTEXT = "fullcontext"    # 长上下文基线（全量历史加载到单个大模型）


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
        return CarmentaAssistant(**kwargs)
    
    elif assistant_type == AssistantType.GENERIC_API:
        from miletalk.assistants.generic.adapter import GenericAPIAdapter
        return GenericAPIAdapter(**kwargs)
    
    elif assistant_type == AssistantType.MEM0:
        # Mem0 使用 GenericAPIAdapter，因为 mem0 服务器符合 ASSISTANT_PROTOCOL
        # 自动启动：如果服务器未运行，自动在后台拉起
        from miletalk.assistants.mem0.launcher import ensure_server_running
        api_endpoint = kwargs.get("api_endpoint", "http://localhost:8001")
        if not ensure_server_running(endpoint=api_endpoint):
            raise RuntimeError(
                f"Mem0 服务器无法启动或连接 ({api_endpoint})。"
                f"请检查 .env.mem0 配置或手动运行: python miletalk/assistants/mem0/server.py"
            )
        from miletalk.assistants.generic.adapter import GenericAPIAdapter
        return GenericAPIAdapter(**kwargs)
    
    elif assistant_type == AssistantType.RAG:
        # RAG 使用 GenericAPIAdapter，自动启动服务器
        from miletalk.assistants.rag.launcher import ensure_server_running
        api_endpoint = kwargs.get("api_endpoint", "http://localhost:8002")
        if not ensure_server_running(endpoint=api_endpoint):
            raise RuntimeError(
                f"RAG 服务器无法启动或连接 ({api_endpoint})。"
                f"请检查 .env.rag 配置或手动运行: python miletalk/assistants/rag/server.py"
            )
        from miletalk.assistants.generic.adapter import GenericAPIAdapter
        return GenericAPIAdapter(**kwargs)
    
    elif assistant_type == AssistantType.LETTA:
        # Letta 使用 GenericAPIAdapter，自动启动服务器
        from miletalk.assistants.letta.launcher import ensure_server_running
        api_endpoint = kwargs.get("api_endpoint", "http://localhost:8003")
        if not ensure_server_running(endpoint=api_endpoint):
            raise RuntimeError(
                f"Letta 服务器无法启动或连接 ({api_endpoint})。"
                f"请检查 .env.letta 配置或手动运行: python miletalk/assistants/letta/server.py"
            )
        from miletalk.assistants.generic.adapter import GenericAPIAdapter
        return GenericAPIAdapter(**kwargs)
    
    elif assistant_type == AssistantType.FULL_CONTEXT:
        # Full Context 使用 GenericAPIAdapter，自动启动服务器
        from miletalk.assistants.fullcontext.launcher import ensure_server_running
        api_endpoint = kwargs.get("api_endpoint", "http://localhost:8004")
        if not ensure_server_running(endpoint=api_endpoint):
            raise RuntimeError(
                f"Full Context 服务器无法启动或连接 ({api_endpoint})。"
                f"请检查 .env.fullcontext 配置或手动运行: python miletalk/assistants/fullcontext/server.py"
            )
        from miletalk.assistants.generic.adapter import GenericAPIAdapter
        return GenericAPIAdapter(**kwargs)
    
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
