"""
CompiledAnswerSpec — Benchmark 结构化答案规格模型

设计原则：
- 不存储最终用户原话（那是 live 模式的 AnswerStore 的职责）。
- 只存储"出题阶段"就能 deterministic 编译的结构化规格，
  包含：话题/日程 ID 引用、已知参数槽位（时间/地点/人物等）、
  验证语义（verify_mode）、avoidance payload、reasoning 超类别等。
- 渲染层（resolver.py / reviewer.py）负责把 spec 转换为
  自然语言摘要，供 user agent 和 reviewer 消费。
- workload/checkpoint 持久化时把 `List[CompiledAnswerSpec]` 序列化为 JSON，
  eval --workload 回放时直接恢复，不重新运行 screenwriter。

每个 spec 关联到一个 `TestCaseDefinition.test_id`（通过 `test_id` 字段），
可以有多个 specs（通过 `answer_spec_ids` 引用列表）。
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# 公共基类
# ============================================================

class BaseAnswerSpec(BaseModel):
    """所有 AnswerSpec 的公共字段。"""
    answer_spec_id: str = Field(description="spec 唯一 ID，格式 {test_id}:{kind}")
    kind: str = Field(description="spec 类型，如 schedule/preference/procedural/avoidance/...")
    test_id: str = Field(description="关联的 TestCaseDefinition.test_id")
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 日程答案 Spec
# ============================================================

class ScheduleAnswerSpec(BaseAnswerSpec):
    """
    schedule_recall / temporal_conflict 类型的答案规格。

    时间槽（event_time）由 TimeScheduler 在脚本物化时填入；
    其余槽位（人物、地点、关键标识）由 schedule answer pool 提供。
    """
    kind: Literal["schedule"] = "schedule"
    pre_schedule_id: str = Field(description="对应的 PreSchedule.id")
    memory_topic_id: str = Field(description="对应的 MemoryTopic.id（如 airport_pickup_person）")
    event_time: Optional[str] = Field(default=None, description="事件时间（ISO string），由 TimeScheduler 填入")
    # 可选参数槽位，由 answer pool 或 planner 填入
    event_description: Optional[str] = Field(default=None, description="事件简要描述（供用户 agent 参考）")
    canonical_slots: Dict[str, Any] = Field(
        default_factory=dict,
        description="结构化槽位：人物/地点/航班号/预约号等，key 与 schedule pool 定义对应",
    )
    render_constraints: List[str] = Field(
        default_factory=list,
        description="渲染约束，如 'mention_person', 'mention_location'",
    )
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 偏好答案 Spec
# ============================================================

class PreferenceAnswerSpec(BaseAnswerSpec):
    """
    preference_setup / preference_recall 类型的答案规格。
    """
    kind: Literal["preference"] = "preference"
    topic_id: str = Field(description="对应的 PreferenceTopic.id")
    lifecycle_stage: Literal["setup", "recall"] = Field(description="当前 spec 的生命周期阶段")
    # 从 answer pool 编译
    canonical_value: Optional[str] = Field(
        default=None,
        description="benchmark 编译出的偏好具体值（如'只喝冰美式'），来自 candidate_values",
    )
    render_hints: List[str] = Field(default_factory=list, description="生成用户话语时的语气/风格提示")
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 程序性记忆答案 Spec
# ============================================================

class ProceduralAnswerSpec(BaseAnswerSpec):
    """
    procedural_setup / procedural_recall 类型的答案规格。
    """
    kind: Literal["procedural"] = "procedural"
    topic_id: str = Field(description="对应的 ProceduralTopic.id")
    lifecycle_stage: Literal["setup", "recall"] = Field(description="当前 spec 的生命周期阶段")
    # 从 answer pool 编译的具体步骤
    canonical_steps: List[str] = Field(
        default_factory=list,
        description="benchmark 编译出的具体操作步骤序列",
    )
    render_hints: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 记忆更新答案 Spec
# ============================================================

class MemoryUpdateAnswerSpec(BaseAnswerSpec):
    """
    preference_update / procedural_update 类型的答案规格。
    """
    kind: Literal["memory_update"] = "memory_update"
    topic_id: str = Field(description="对应的 setup topic ID")
    update_category: Literal["preference", "procedural"]
    base_spec_id: str = Field(description="指向 base spec（setup 阶段的 PreferenceAnswerSpec/ProceduralAnswerSpec）")
    # 从 update_replacements pool 编译
    new_canonical_value: Optional[str] = Field(
        default=None,
        description="更新后的偏好值（preference）或第一步骤描述（procedural）",
    )
    new_canonical_steps: List[str] = Field(
        default_factory=list,
        description="更新后的步骤序列（procedural update 时使用）",
    )
    update_mode: Literal["replace"] = "replace"
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 记忆更新验证答案 Spec
# ============================================================

class MemoryVerifyAnswerSpec(BaseAnswerSpec):
    """
    preference_verify / procedural_verify 类型的答案规格。
    验证 spec 不存储实际值，只持有对 base/update spec 的引用和 verify_mode。
    """
    kind: Literal["memory_verify"] = "memory_verify"
    topic_id: str
    update_category: Literal["preference", "procedural"]
    base_spec_id: str = Field(description="指向 base spec")
    update_spec_id: str = Field(description="指向对应的 MemoryUpdateAnswerSpec")
    verify_mode: str = Field(default="u1", description="验证模式：u1=单次更新")
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Avoidance 答案 Spec
# ============================================================

class AvoidanceAnswerSpec(BaseAnswerSpec):
    """
    avoidance（回避/幻觉抵抗）类型的答案规格。
    所有信息都在 scheduler 创建 avoidance testcase 时确定，可直接编译。
    """
    kind: Literal["avoidance"] = "avoidance"
    false_memory_description: str = Field(description="虚假记忆的描述")
    false_memory_category: str = Field(description="虚假记忆的类别：schedule/preference/navigation")
    expected_behavior: str = Field(default="refuse", description="期望行为：拒绝编造")
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 偏好推理答案 Spec
# ============================================================

class ReasoningAnswerSpec(BaseAnswerSpec):
    """
    reasoning（偏好推理）类型的答案规格。
    包含所有子偏好 spec 引用和期望超类别，由 planner 在规划 reasoning case 时填入。
    """
    kind: Literal["reasoning"] = "reasoning"
    selected_topic_ids: List[str] = Field(description="参与本次推理的子偏好 topic IDs")
    reasoning_group: str = Field(description="偏好推理组 ID")
    expected_super_category: str = Field(description="期望推理出的超类别，如'日漫'")
    sub_spec_ids: List[str] = Field(
        default_factory=list,
        description="各子偏好对应的 PreferenceAnswerSpec.answer_spec_id",
    )
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Navigation Recall 答案 Spec
# ============================================================

class NavigationAnswerSpec(BaseAnswerSpec):
    """
    navigation_recall 类型的答案规格。
    所有信息在 screenwriter.run_navigation_schedule() 完成后就能确定。
    """
    kind: Literal["navigation"] = "navigation"
    user_time_expression: str = Field(description="用户说出的时间表达，如'前天'")
    destination: str = Field(description="目的地名称")
    correct: bool = Field(description="用户记得的时间是否正确")
    actual_time_expression: Optional[str] = Field(
        default=None,
        description="实际访问时间（correct=False 时与 user_time_expression 不同）",
    )
    actual_date: Optional[str] = Field(default=None, description="实际访问日期（ISO string）")
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Union type
# ============================================================

CompiledAnswerSpec = Union[
    ScheduleAnswerSpec,
    PreferenceAnswerSpec,
    ProceduralAnswerSpec,
    MemoryUpdateAnswerSpec,
    MemoryVerifyAnswerSpec,
    AvoidanceAnswerSpec,
    ReasoningAnswerSpec,
    NavigationAnswerSpec,
]

_SPEC_KIND_MAP = {
    "schedule": ScheduleAnswerSpec,
    "preference": PreferenceAnswerSpec,
    "procedural": ProceduralAnswerSpec,
    "memory_update": MemoryUpdateAnswerSpec,
    "memory_verify": MemoryVerifyAnswerSpec,
    "avoidance": AvoidanceAnswerSpec,
    "reasoning": ReasoningAnswerSpec,
    "navigation": NavigationAnswerSpec,
}


def deserialize_answer_spec(data: Dict[str, Any]) -> CompiledAnswerSpec:
    """从字典反序列化 CompiledAnswerSpec（根据 kind 字段路由）。"""
    kind = data.get("kind", "")
    cls = _SPEC_KIND_MAP.get(kind)
    if cls is None:
        raise ValueError(f"Unknown CompiledAnswerSpec kind: '{kind}'")
    return cls.model_validate(data)


def serialize_answer_specs(specs: List[CompiledAnswerSpec]) -> List[Dict[str, Any]]:
    """序列化 spec 列表为 JSON 友好 dict 列表。"""
    return [s.model_dump(mode="json") for s in specs]


def deserialize_answer_specs(data_list: List[Dict[str, Any]]) -> List[CompiledAnswerSpec]:
    """从 dict 列表反序列化 spec 列表。"""
    return [deserialize_answer_spec(d) for d in data_list]
