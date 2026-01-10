# miletalk/skills/base.py
"""
Skill 基类定义

Skill = Configuration：每个 Skill 是一个独立的、可插拔的 SOP。
"""

import yaml
from typing import List, Optional, Dict, Any
from pathlib import Path
from pydantic import BaseModel, Field


class SkillDefinition(BaseModel):
    """
    Skill 定义
    
    从 SKILL.md 文件加载，包含：
    - name: Skill 名称（唯一标识）
    - description: Skill 描述（用于 LLM 路由决策）
    - tool_names: 该 Skill 需要的工具名称列表
    - instructions: SOP 指令（专用 System Prompt）
    """
    name: str = Field(..., description="Skill 名称")
    description: str = Field(..., description="Skill 描述，用于路由决策")
    tool_names: List[str] = Field(default_factory=list, description="需要的工具名称列表")
    instructions: str = Field(..., description="SOP 指令")
    
    # 可选的额外配置
    max_iterations: int = Field(default=5, description="最大工具调用次数")
    
    @classmethod
    def load_from_file(cls, path: str | Path) -> "SkillDefinition":
        """
        从 SKILL.md 文件加载 Skill 定义
        
        文件格式：
        ---
        name: skill_name
        description: 描述
        tools:
          - tool1
          - tool2
        ---
        
        # Markdown 正文（SOP 指令）
        ...
        
        Args:
            path: SKILL.md 文件路径
        
        Returns:
            SkillDefinition 实例
        """
        path = Path(path)
        
        if not path.exists():
            raise FileNotFoundError(f"Skill 文件不存在: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return cls.parse_content(content)
    
    @classmethod
    def parse_content(cls, content: str) -> "SkillDefinition":
        """
        解析 SKILL.md 内容
        
        Args:
            content: 文件内容
        
        Returns:
            SkillDefinition 实例
        """
        # 分离 YAML 头和 Markdown 正文
        if not content.startswith("---"):
            raise ValueError("Invalid SKILL.md format: 必须以 --- 开头")
        
        parts = content.split("---", 2)
        if len(parts) < 3:
            raise ValueError("Invalid SKILL.md format: 缺少 YAML 头或 Markdown 正文")
        
        _, yaml_str, markdown_str = parts
        
        # 解析 YAML 元数据
        try:
            meta = yaml.safe_load(yaml_str)
        except yaml.YAMLError as e:
            raise ValueError(f"YAML 解析错误: {e}")
        
        if not isinstance(meta, dict):
            raise ValueError("Invalid SKILL.md format: YAML 头必须是字典")
        
        # 验证必需字段
        if "name" not in meta:
            raise ValueError("Invalid SKILL.md format: 缺少 name 字段")
        if "description" not in meta:
            raise ValueError("Invalid SKILL.md format: 缺少 description 字段")
        
        return cls(
            name=meta["name"],
            description=meta["description"],
            tool_names=meta.get("tools", []),
            instructions=markdown_str.strip(),
            max_iterations=meta.get("max_iterations", 5),
        )
    
    def get_router_description(self) -> str:
        """
        获取用于路由的描述（供 LLM 判断是否激活该 Skill）
        """
        return f"{self.name}: {self.description}"

