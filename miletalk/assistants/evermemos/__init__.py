# miletalk/assistants/evermemos/__init__.py
"""
EverMemOS - 专用车机记忆系统适配器

特点：
- 调用外部 API
- 有自己的工具系统和记忆管理
- 工具调用需要映射到我们的格式
- 记忆管理是黑盒
"""

from miletalk.assistants.evermemos.adapter import EverMemOSAdapter

__all__ = ["EverMemOSAdapter"]
