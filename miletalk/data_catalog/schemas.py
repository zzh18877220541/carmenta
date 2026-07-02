"""
benchmark/schema.py
benchmark 专用 Pydantic 数据模型，确保 data files 可验证。
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# Profile
# ============================================================

class BenchmarkUserProfile(BaseModel):
    """benchmark profile 里内嵌的 user_profile 字段"""
    name: str
    gender: str
    age: Optional[int] = None
    city: Optional[str] = None
    home_address: str
    work_address: Optional[str] = None
    hometown_city: Optional[str] = None
    hometown_address: Optional[str] = None
    child_name: Optional[str] = None
    child_age: Optional[int] = None
    child_school_type: Optional[str] = None
    child_school_address: Optional[str] = None
    music_preference: Optional[str] = None
    driving_style: Optional[str] = None
    car_model: Optional[str] = None
    plate_number: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    model_config = ConfigDict(extra="allow")


class BenchmarkProfile(BaseModel):
    """benchmark/profiles.yaml 中的单个 profile 条目"""
    id: str = Field(description="稳定的 benchmark profile ID，如 p001")
    user_profile: BenchmarkUserProfile
    tags: List[str] = Field(
        default_factory=list,
        description="能力/特征标签，如 employed / parent / electric / fuel",
    )
    notes: Optional[str] = None
    model_config = ConfigDict(extra="forbid")

    def to_user_profile_dict(self, inject_profile_id: bool = True) -> Dict[str, Any]:
        """转成 UserProfile.model_validate() 可用的 dict，并可选注入 benchmark_profile_id"""
        d = self.user_profile.model_dump(mode="json")
        if inject_profile_id:
            d.setdefault("metadata", {})
            d["metadata"]["benchmark_profile_id"] = self.id
        return d

    def has_tag(self, tag: str) -> bool:
        return tag in self.tags

    def get_car_type(self) -> Optional[str]:
        """从 tags 推断 car_type ('electric' / 'fuel' / 'phev' / None)"""
        for t in ("electric", "fuel", "phev"):
            if t in self.tags:
                return t
        return None


# ============================================================
# Preference answer
# ============================================================

class PreferenceCanonicalAnswer(BaseModel):
    """单个 (topic_id, profile_id) 偏好 canonical answer"""
    canonical_value: str
    update_replacements: List[str] = Field(default_factory=list)
    render_hints: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Procedural answer
# ============================================================

class ProceduralCanonicalAnswer(BaseModel):
    """单个 (topic_id, profile_id) 程序性记忆 canonical answer"""
    canonical_steps: List[str]
    update_replacements: List[List[str]] = Field(default_factory=list)
    render_hints: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Reasoning truth pack / taxonomy
# ============================================================

class ReasoningProfileAnswer(BaseModel):
    """单个 (domain_id, profile_id) reasoning canonical label。"""
    label_id: str
    model_config = ConfigDict(extra="forbid")


class ReasoningEvidenceItem(BaseModel):
    """reasoning_topic.yaml 中单条 setup evidence 蓝图。"""
    id: str
    domain_id: str
    label_id: str
    name: str
    description: str
    user_line: str
    canonical_value: str
    render_hints: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


class ReasoningLabelDefinition(BaseModel):
    """taxonomy 中单个 label 的定义。"""
    label_name: str
    model_config = ConfigDict(extra="forbid")


class ReasoningDomainDefinition(BaseModel):
    """taxonomy 中单个 domain 的定义。"""
    domain_name: str
    labels: Dict[str, ReasoningLabelDefinition] = Field(default_factory=dict)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Schedule answer
# ============================================================

class ScheduleAnswer(BaseModel):
    """单个 (memory_topic_id, profile_id) schedule answer"""
    mode: str = Field(default="replace", description="'replace' 或 'merge'")
    canonical_slots: Dict[str, Any] = Field(default_factory=dict)
    model_config = ConfigDict(extra="forbid")


class ProfileTruthPackEntry(BaseModel):
    """profile_truth_pack.yaml 中单个 profile 的统一 truth entry。"""
    preferences: Dict[str, PreferenceCanonicalAnswer] = Field(default_factory=dict)
    procedurals: Dict[str, ProceduralCanonicalAnswer] = Field(default_factory=dict)
    reasoning: Dict[str, ReasoningProfileAnswer] = Field(default_factory=dict)
    schedules: Dict[str, ScheduleAnswer] = Field(default_factory=dict)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Avoidance false-memory pool
# ============================================================

class AvoidanceFalseMemory(BaseModel):
    """data/avoidance_false_memories.yaml 中单条 false-memory 候选。"""
    id: str
    category: Literal["schedule", "preference", "navigation"]
    description: str
    conflict_terms: List[str] = Field(default_factory=list)
    expected_behavior: str = "refuse"
    model_config = ConfigDict(extra="forbid")


class AvoidanceConflict(BaseModel):
    """false-memory 候选与真实 benchmark/workload 事实的冲突记录。"""
    false_memory_id: str
    false_memory_description: str
    matched_term: str
    truth_source: str
    truth_text: str
    reason: str
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Coverage targets
# ============================================================

class CoverageTargets(BaseModel):
    """benchmark/coverage_targets.yaml 中的完整配置"""
    capability_targets: Dict[str, int] = Field(default_factory=dict)
    lifecycle_targets: Dict[str, int] = Field(default_factory=dict)
    case_type_targets: Dict[str, int] = Field(default_factory=dict)
    profile_dimension_targets: Dict[str, int] = Field(default_factory=dict)
    model_config = ConfigDict(extra="allow")


# ============================================================
# Auditor report
# ============================================================

class ValidationError(BaseModel):
    """单条 hard validation 错误"""
    rule: str
    message: str
    context: Dict[str, Any] = Field(default_factory=dict)
    model_config = ConfigDict(extra="forbid")


class CoverageReport(BaseModel):
    """覆盖统计报告"""
    total_scripts: int = 0
    total_cases: int = 0
    capability_counts: Dict[str, int] = Field(default_factory=dict)
    lifecycle_counts: Dict[str, int] = Field(default_factory=dict)
    case_type_counts: Dict[str, int] = Field(default_factory=dict)
    topics_covered: List[str] = Field(default_factory=list)
    topics_defined_not_covered: List[str] = Field(default_factory=list)
    target_gaps: Dict[str, Any] = Field(
        default_factory=dict,
        description="targets 中未达标的项，{key: {required, actual}}",
    )
    model_config = ConfigDict(extra="allow")


class AuditorReport(BaseModel):
    """BenchmarkAuditor 完整产物"""
    passed: bool
    profile_id: Optional[str] = None
    validation_errors: List[ValidationError] = Field(default_factory=list)
    coverage: CoverageReport = Field(default_factory=CoverageReport)
    model_config = ConfigDict(extra="allow")
