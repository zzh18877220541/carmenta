# miletalk/evaluation/agents/__init__.py
"""
评估框架的 Agents

这些 Agent 是评估框架的核心组件，负责数据编排和质量评估。
它们与被评估的助手系统是分离的。

数据编排 Agents：
- screenwriter: 生成对话脚本
- time_scheduler: 时间调度
- director: 阶段控制
- user: 用户模拟
- profile_generator: 用户画像生成
- scenario_validator: 场景验证

质量评估 Agents：
- answer_checker: 答案检查
- reviewer: 质量审核

辅助 Agents：
- world_knowledge: 世界知识生成
"""

from miletalk.evaluation.agents.screenwriter import (
    screenwriter, 
    ScreenwriterAgent, 
    NavigationSyncState,
    random_select_topics,
    SelectedTopics,
)
from miletalk.evaluation.agents.time_scheduler import time_scheduler, TimeSchedulerAgent
from miletalk.evaluation.agents.director import director, DirectorAgent
from miletalk.evaluation.agents.user import user, UserAgent
from miletalk.evaluation.agents.profile_generator import profile_generator, ProfileGeneratorAgent
from miletalk.evaluation.agents.scenario_validator import scenario_validator, ScenarioValidatorAgent
from miletalk.evaluation.agents.answer_checker import answer_checker, AnswerCheckerAgent
from miletalk.evaluation.agents.reviewer import reviewer, ReviewerAgent
from miletalk.evaluation.agents.world_knowledge import get_world_knowledge_agent, WorldKnowledgeAgent

__all__ = [
    # 数据编排
    "screenwriter", "ScreenwriterAgent", "NavigationSyncState",
    "random_select_topics", "SelectedTopics",
    "time_scheduler", "TimeSchedulerAgent",
    "director", "DirectorAgent",
    "user", "UserAgent",
    "profile_generator", "ProfileGeneratorAgent",
    "scenario_validator", "ScenarioValidatorAgent",
    
    # 质量评估
    "answer_checker", "AnswerCheckerAgent",
    "reviewer", "ReviewerAgent",
    
    # 辅助
    "get_world_knowledge_agent", "WorldKnowledgeAgent",
]
