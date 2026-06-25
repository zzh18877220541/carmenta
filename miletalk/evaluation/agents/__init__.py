# miletalk/evaluation/agents/__init__.py
"""
评估框架的 Agents

这些 Agent 是评估框架的核心组件，负责数据编排和质量评估。
它们与被评估的助手系统是分离的。

数据编排 Agents：
- director: 阶段控制
- user: 用户模拟
- scenario_validator: 场景验证

质量评估 Agents：
- reviewer: 质量审核

辅助 Agents：
- world_knowledge: 世界知识生成

（screenwriter / profile_generator / location_planner / answer_generator
 已迁至 miletalk.evaluation.workload_build。）
"""

from miletalk.evaluation.agents.director import director, DirectorAgent
from miletalk.evaluation.agents.user import user, UserAgent
from miletalk.evaluation.agents.scenario_validator import scenario_validator, ScenarioValidatorAgent
from miletalk.evaluation.agents.reviewer import reviewer, ReviewerAgent
from miletalk.evaluation.agents.world_knowledge import get_world_knowledge_agent, WorldKnowledgeAgent
__all__ = [
    # 数据编排
    "director", "DirectorAgent",
    "user", "UserAgent",
    "scenario_validator", "ScenarioValidatorAgent",
    
    # 质量评估
    "reviewer", "ReviewerAgent",
    
    # 辅助
    "get_world_knowledge_agent", "WorldKnowledgeAgent",
]
