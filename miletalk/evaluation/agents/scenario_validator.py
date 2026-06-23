"""
场景验证器（纯规则实现，不依赖 LLM）。

原 LLM 版本已移除，规则逻辑见 miletalk/evaluation/benchmark/scenario_rules.py。
保留 ScenarioValidatorAgent 类与 validate 接口以兼容 scheduler 调用。
"""
from __future__ import annotations
from typing import Optional

from miletalk.core.models import Scenario, UserProfile
from miletalk.evaluation.benchmark.scenario_rules import validate_scenario


class ScenarioValidatorAgent:
    """场景验证器：委托给纯规则函数。"""

    def validate(
        self,
        scenario: Scenario,
        user_profile: UserProfile,
        callbacks: list = None,
    ) -> tuple[bool, str]:
        """验证场景是否适合用户。

        Args:
            scenario: 待验证的场景
            user_profile: 用户档案
            callbacks: 兼容旧接口，规则版不使用

        Returns:
            元组 (is_valid, reason)
        """
        return validate_scenario(scenario, user_profile)


# 创建全局实例
scenario_validator = ScenarioValidatorAgent()
