# miletalk/assistants/__init__.py
"""
助手抽象层 - 支持多种助手实现的可插拔架构

三种助手类型：
1. Carmenta (WhiteBox): 自研白盒助手，完全可控可观测
2. EverMemOS (BlackBox Specialized): 专用车机记忆系统，有自己的工具系统
3. SuperMate (BlackBox Generic): 通用记忆系统，使用我们提供的工具
"""

from enum import Enum
from typing import Union, Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from miletalk.core.memorytools import MemoryTools
    from miletalk.core.navigationtools import NavigationTools


class AssistantType(Enum):
    """助手类型枚举"""
    CARMENTA = "carmenta"           # 自研白盒助手
    EVERMEMOS = "evermemos"         # EverMemOS 专用记忆系统
    SUPERMATE = "supermate"         # 通用记忆系统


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
            - EverMemOS: api_endpoint, api_key
            - SuperMate: llm, tools
    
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
        
        # 创建 EverMemOS 助手
        assistant = create_assistant(
            AssistantType.EVERMEMOS,
            api_endpoint="https://api.evermemos.com/v1",
            api_key="your-api-key",
        )
        
        # 创建 SuperMate 助手
        assistant = create_assistant(
            AssistantType.SUPERMATE,
            llm=get_llm("gpt-4"),
            tools=get_all_tools(),
        )
    """
    from miletalk.assistants.interface import AssistantInterface
    
    if isinstance(assistant_type, str):
        assistant_type = AssistantType(assistant_type)
    
    if assistant_type == AssistantType.CARMENTA:
        from miletalk.assistants.carmenta import CarmentaAssistant
        return CarmentaAssistant(**kwargs)
    
    elif assistant_type == AssistantType.EVERMEMOS:
        from miletalk.assistants.evermemos import EverMemOSAdapter
        return EverMemOSAdapter(**kwargs)
    
    elif assistant_type == AssistantType.SUPERMATE:
        from miletalk.assistants.supermate import SuperMateAssistant
        return SuperMateAssistant(**kwargs)
    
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
