# miletalk/assistants/carmenta/__init__.py
"""
Carmenta - 自研白盒助手

特点：
- 完全可控和可观测
- 内置 manager/recaller/navigator
- 使用 Skill 系统处理复杂任务
- 支持真实工具调用

内部组件：
- CarmentaAssistant: 主助手类
- ManagerAgent: 记忆管理
- RecallerAgent: 记忆召回
- NavigatorAgent: 导航处理
- skills/: Skill 系统
"""

from miletalk.assistants.carmenta.assistant import CarmentaAssistant, get_carmenta_assistant

__all__ = [
    "CarmentaAssistant",
    "get_carmenta_assistant",
]
