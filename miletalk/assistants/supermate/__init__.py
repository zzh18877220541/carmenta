# miletalk/assistants/supermate/__init__.py
"""
SuperMate - 通用记忆系统助手

特点：
- 使用我们提供的工具
- 记忆管理透明可见
- 可以是任何支持 function calling 的 LLM
- 适合评估通用 LLM 的记忆能力
"""

from miletalk.assistants.supermate.assistant import SuperMateAssistant

__all__ = ["SuperMateAssistant"]
