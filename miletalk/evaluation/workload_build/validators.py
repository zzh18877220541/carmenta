"""Workload-build validators."""
from __future__ import annotations

from miletalk.core.models import Scenario, UserProfile
from miletalk.data_catalog.scenario_rules import validate_scenario


class ScenarioValidatorAgent:
    """Rule-based scenario validator used during workload build."""

    def validate(
        self,
        scenario: Scenario,
        user_profile: UserProfile,
        callbacks: list = None,
    ) -> tuple[bool, str]:
        return validate_scenario(scenario, user_profile)


scenario_validator = ScenarioValidatorAgent()
