# miletalk/assistants/supermate/__init__.py
"""
SuperMate - 通用记忆系统助手

两种模式：
1. SuperMateAssistant: 使用我们提供的工具，记忆管理透明可见
2. SuperMateAPIAdapter: 通过 HTTP API 调用远程 SuperMate 服务（黑盒）

特点：
- SuperMateAssistant: 适合评估通用 LLM 的记忆能力
- SuperMateAPIAdapter: 适合评估远程 SuperMate 服务

模块结构：
- adapter.py: SuperMateAPIAdapter 主类，实现 AssistantInterface
- api_client.py: HTTP 客户端，负责与 SuperMate API 通信
- response_parser.py: 响应解析器，解析 API 响应
- tool_mapper.py: 工具映射器，映射 SuperMate 工具格式到标准格式
"""

from miletalk.assistants.supermate.assistant import SuperMateAssistant
from miletalk.assistants.supermate.adapter import SuperMateAPIAdapter, get_supermate_api_adapter
from miletalk.assistants.supermate.api_client import SuperMateAPIClient
from miletalk.assistants.supermate.response_parser import SuperMateResponseParser
from miletalk.assistants.supermate.tool_mapper import SuperMateToolMapper

__all__ = [
    "SuperMateAssistant",
    "SuperMateAPIAdapter",
    "get_supermate_api_adapter",
    "SuperMateAPIClient",
    "SuperMateResponseParser",
    "SuperMateToolMapper",
]
