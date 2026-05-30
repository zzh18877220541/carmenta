# miletalk/skills/registry.py
"""
Skill 注册表 - 加载和管理所有 Skill

提供：
1. 自动发现和加载 skills 目录下的所有 Skill
2. 根据名称获取 Skill
3. 获取所有 Skill 的路由描述
"""

from typing import Dict, List, Optional
from pathlib import Path

from miletalk.assistants.carmenta.skills.base import SkillDefinition


# Skills 目录路径
SKILLS_DIR = Path(__file__).parent


class SkillRegistry:
    """
    Skill 注册表
    
    单例模式，管理所有已加载的 Skill
    """
    
    def __init__(self):
        self._skills: Dict[str, SkillDefinition] = {}
        self._loaded = False
    
    def load_all_skills(self, skills_dir: Optional[Path] = None) -> None:
        """
        加载所有 Skill
        
        自动扫描 skills 目录下的所有子目录，
        查找 SKILL.md 文件并加载。
        
        Args:
            skills_dir: Skills 目录路径，默认为 miletalk/skills/
        """
        if skills_dir is None:
            skills_dir = SKILLS_DIR
        
        self._skills.clear()
        
        # 扫描所有子目录
        for skill_path in skills_dir.iterdir():
            if skill_path.is_dir() and not skill_path.name.startswith("_"):
                skill_file = skill_path / "SKILL.md"
                if skill_file.exists():
                    try:
                        skill = SkillDefinition.load_from_file(skill_file)
                        self._skills[skill.name] = skill
                        print(f"📚 [Skill] 已加载: {skill.name}")
                    except Exception as e:
                        print(f"⚠️  [Skill] 加载失败 {skill_path.name}: {e}")
        
        self._loaded = True
        print(f"📚 [Skill] 共加载 {len(self._skills)} 个 Skill")
    
    def get_skill(self, name: str) -> Optional[SkillDefinition]:
        """
        根据名称获取 Skill
        
        Args:
            name: Skill 名称
        
        Returns:
            SkillDefinition 或 None
        """
        if not self._loaded:
            self.load_all_skills()
        
        return self._skills.get(name)
    
    def get_all_skills(self) -> List[SkillDefinition]:
        """
        获取所有 Skill
        
        Returns:
            所有 SkillDefinition 列表
        """
        if not self._loaded:
            self.load_all_skills()
        
        return list(self._skills.values())
    
    def get_skill_names(self) -> List[str]:
        """
        获取所有 Skill 名称
        
        Returns:
            Skill 名称列表
        """
        if not self._loaded:
            self.load_all_skills()
        
        return list(self._skills.keys())
    
    def get_router_descriptions(self) -> str:
        """
        获取所有 Skill 的路由描述（用于 LLM 决策）
        
        Returns:
            格式化的描述字符串
        """
        if not self._loaded:
            self.load_all_skills()
        
        if not self._skills:
            return "无可用技能"
        
        descriptions = []
        for skill in self._skills.values():
            descriptions.append(f"- {skill.get_router_description()}")
        
        return "\n".join(descriptions)


# ============================================================
# 全局单例
# ============================================================

_skill_registry: Optional[SkillRegistry] = None


def get_skill_registry() -> SkillRegistry:
    """
    获取 Skill 注册表单例
    
    Returns:
        SkillRegistry 实例
    """
    global _skill_registry
    if _skill_registry is None:
        _skill_registry = SkillRegistry()
    return _skill_registry


def get_skill(name: str) -> Optional[SkillDefinition]:
    """
    便捷函数：根据名称获取 Skill
    
    Args:
        name: Skill 名称
    
    Returns:
        SkillDefinition 或 None
    """
    return get_skill_registry().get_skill(name)

