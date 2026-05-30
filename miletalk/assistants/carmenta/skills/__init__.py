# miletalk/assistants/carmenta/skills/__init__.py
"""
Carmenta Skill System

Skill 是一段独立的、可插拔的 SOP（标准作业程序），
用于处理复杂的垂直领域逻辑，如导航历史回溯、车辆诊断等。

每个 Skill 包含：
1. 元数据 (Metadata)：名字、描述（用于路由）、需要绑定的工具
2. SOP 指令 (Instructions)：专门的 System Prompt
3. 专用工具 (Tools)：只有在该 Skill 激活时才挂载的工具
"""

from miletalk.assistants.carmenta.skills.base import SkillDefinition
from miletalk.assistants.carmenta.skills.registry import SkillRegistry, get_skill_registry

__all__ = [
    "SkillDefinition",
    "SkillRegistry", 
    "get_skill_registry",
]
