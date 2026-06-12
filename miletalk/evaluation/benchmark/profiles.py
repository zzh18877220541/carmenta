"""
benchmark/profiles.py
冻结 benchmark profile 的注册表、加载逻辑，以及 tags 推断工具。
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from miletalk.evaluation.benchmark.schema import BenchmarkProfile

_PROFILES_PATH = Path(__file__).resolve().parents[3] / "data" / "benchmark" / "profiles.yaml"

_registry: Optional["ProfileRegistry"] = None


# ============================================================
# Tag 推断
# ============================================================

# 电动车关键词（car_model 里包含这些词就认定为 electric）
# 虚构品牌动力归属：electric = Veltrix / Aurorra / Driveln
_ELECTRIC_KEYWORDS = ["Veltrix", "Aurorra", "Driveln"]
# phev/混动：Quintor / Strandive / Junipeer（也兼容显式 PHEV/HEV 标注）
_PHEV_KEYWORDS = ["Quintor", "Strandive", "Junipeer", "PHEV", "HEV", "hybrid"]
_FUEL_KEYWORDS = []  # 剩余（Vorenza / Halcyne 等）都视作燃油

# 无职业关键词（与 i18n no_job_values 英文世界观对齐）
_NO_JOB_VALUES = ["", "Unemployed", "Retired", "Freelancer", "Homemaker", "Student"]


def infer_tags_from_profile(profile_dict: Dict[str, Any]) -> List[str]:
    """
    从 user_profile dict（UserProfile.model_dump()）自动推断 benchmark tags。

    推断规则：
    - employed / not_employed：来自 metadata.occupation 或 work_address 是否为空
    - parent / no_parent：child_name 或 child_age 是否有值
    - electric / phev / fuel：来自 car_model 关键词匹配
    - has_hometown：hometown_city 是否有值
    """
    tags: List[str] = []

    # employed / not_employed
    occupation = (profile_dict.get("metadata") or {}).get("occupation", "")
    work_address = profile_dict.get("work_address") or ""
    if occupation in _NO_JOB_VALUES or (not occupation and not work_address):
        tags.append("not_employed")
    else:
        tags.append("employed")

    # parent / no_parent
    has_child = bool(profile_dict.get("child_name") or profile_dict.get("child_age"))
    tags.append("parent" if has_child else "no_parent")

    # electric / phev / fuel
    car_model = (profile_dict.get("car_model") or "").lower()
    if any(kw.lower() in car_model for kw in _PHEV_KEYWORDS):
        tags.append("phev")
    elif any(kw.lower() in car_model for kw in _ELECTRIC_KEYWORDS):
        tags.append("electric")
    else:
        tags.append("fuel")

    # has_hometown
    if profile_dict.get("hometown_city"):
        tags.append("has_hometown")

    return tags


class ProfileRegistry:
    """
    冻结 benchmark profile 注册表。

    懒加载，模块级单例通过 get_registry() 获取。
    """

    def __init__(self, path: Path = _PROFILES_PATH):
        self._path = path
        self._profiles: Dict[str, BenchmarkProfile] = {}
        self._load()

    def _load(self) -> None:
        if not self._path.exists():
            raise FileNotFoundError(f"Benchmark profiles file not found: {self._path}")
        with self._path.open(encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        if not raw or not isinstance(raw, list):
            # 文件为空或仅含注释，跳过（等待 benchmark-generate-profiles 命令填充）
            return
        for item in raw:
            profile = BenchmarkProfile.model_validate(item)
            self._profiles[profile.id] = profile

    @property
    def profile_ids(self) -> List[str]:
        return list(self._profiles.keys())

    def get(self, profile_id: str) -> Optional[BenchmarkProfile]:
        return self._profiles.get(profile_id)

    def get_all(self) -> List[BenchmarkProfile]:
        return list(self._profiles.values())

    def filter_by_tag(self, tag: str) -> List[BenchmarkProfile]:
        return [p for p in self._profiles.values() if p.has_tag(tag)]

    def __len__(self) -> int:
        return len(self._profiles)


def get_registry() -> ProfileRegistry:
    global _registry
    if _registry is None:
        _registry = ProfileRegistry()
    return _registry


def get_benchmark_profile(profile_id: str) -> Optional[BenchmarkProfile]:
    """按 profile_id 获取冻结 profile，找不到返回 None。"""
    return get_registry().get(profile_id)
