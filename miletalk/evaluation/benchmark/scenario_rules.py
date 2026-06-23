"""
场景规则验证（纯规则，不依赖 LLM）。

替代原 ScenarioValidatorAgent 的 LLM 判断，用确定性规则覆盖：
1. 车辆能源类型匹配（加油场景→燃油车，充电场景→电动车）
2. 子女要求（requires_children 标记的场景→用户须有子女）
3. 通勤场景要求（通勤场景→用户须有职业）
4. 其他场景默认通过（原 prompt 也要求宽松判断）
"""
from __future__ import annotations

from typing import Tuple

from miletalk.core.models import Scenario, UserProfile


# 复用 profiles.py 的虚构品牌动力归属（单一事实源）
_ELECTRIC_KEYWORDS = ["Veltrix", "Aurorra", "Driveln"]
_PHEV_KEYWORDS = ["Quintor", "Strandive", "Junipeer", "PHEV", "HEV", "hybrid"]
_NO_JOB_VALUES = ["", "Unemployed", "Retired", "Freelancer", "Homemaker", "Student"]

_CHARGE_KEYWORDS = ["charge", "charging", "battery", "ev_charge"]
_FUEL_KEYWORDS = ["gas station", "refuel", "fuel", "gasoline"]
_COMMUTE_KEYWORDS = ["commute"]
_WORK_DESTINATION = "work"


def infer_energy_type(car_model: str) -> str:
    """判断车辆能源类型：electric / phev / fuel。"""
    cm = (car_model or "").lower()
    if any(kw.lower() in cm for kw in _PHEV_KEYWORDS):
        return "phev"
    if any(kw.lower() in cm for kw in _ELECTRIC_KEYWORDS):
        return "electric"
    return "fuel"


def is_employed(user_profile: UserProfile) -> bool:
    """判断用户是否有正式工作。"""
    occ = (user_profile.metadata or {}).get("occupation", "") if user_profile.metadata else ""
    if occ in _NO_JOB_VALUES:
        return False
    return bool(occ or user_profile.work_address)


def has_children(user_profile: UserProfile) -> bool:
    """判断用户是否有未成年子女。"""
    return bool(user_profile.child_name or user_profile.child_age)


def _is_charge_scenario(scenario: Scenario) -> bool:
    text = f"{scenario.id} {scenario.name} {scenario.description or ''} {scenario.destination or ''}".lower()
    return any(kw in text for kw in _CHARGE_KEYWORDS)


def _is_fuel_scenario(scenario: Scenario) -> bool:
    text = f"{scenario.id} {scenario.name} {scenario.description or ''} {scenario.destination or ''}".lower()
    return any(kw in text for kw in _FUEL_KEYWORDS)


def _is_commute_scenario(scenario: Scenario) -> bool:
    text = f"{scenario.id} {scenario.name}".lower()
    return any(kw in text for kw in _COMMUTE_KEYWORDS) or (scenario.destination or "").lower() == _WORK_DESTINATION


def validate_scenario(scenario: Scenario, user_profile: UserProfile) -> Tuple[bool, str]:
    """规则式验证场景是否适合用户。

    Returns:
        (is_valid, reason): 通过时 reason 为空字符串。
    """
    # 1. 车辆能源类型匹配
    energy = infer_energy_type(user_profile.car_model or "")
    if _is_charge_scenario(scenario) and energy == "fuel":
        return False, "燃油车不适用充电场景"
    if _is_fuel_scenario(scenario) and energy == "electric":
        return False, "电动车不适用加油场景"

    # 2. 子女要求
    if scenario.requires_children and not has_children(user_profile):
        return False, "场景需要用户有子女"

    # 3. 通勤场景需有工作
    if _is_commute_scenario(scenario) and not is_employed(user_profile):
        return False, "无职业用户不适用通勤场景"

    # 4. 其他：默认通过
    return True, ""
