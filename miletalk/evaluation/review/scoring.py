"""
MileTalk 正式评分模块

实现 Evaluation.md 定义的三层评分机制：
- Per-Case Score = avg(适用评分维度)
- Per-Capability Score = avg(该能力类下所有 case)
- Overall Score = macro_avg(C1...C7)

设计原则：
- 评分对象是 case，不是 session
- primary_capability 在 build_scoreable_case 时从场景与 test bindings 派生
- 每个总分可追溯到 case 明细和 reviewer 原始判断
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from statistics import mean
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

if TYPE_CHECKING:
    from miletalk.core.models import Script


# ============================================================
# 枚举与常量
# ============================================================

class Capability(str, Enum):
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"
    C4 = "C4"
    C5 = "C5"
    C6 = "C6"
    C7 = "C7"


ALL_CAPABILITIES = [c.value for c in Capability]

CAPABILITY_NAMES = {
    "C1": "精准检索",
    "C2": "时间与状态推理",
    "C3": "更新与版本管理",
    "C4": "归纳与抽象推理",
    "C5": "程序性学习",
    "C6": "主动服务",
    "C7": "校准与幻觉抵抗",
}

_CASE_TYPE_TO_CAPABILITY = {
    "schedule_recall": "C1",
    "navigation_recall": "C2",
    "preference_recall": "C1",
    "preference_update": "C3",
    "procedural_recall_explicit": "C5",
    "procedural_recall_implicit": "C5",
    "procedural_update": "C3",
    "avoidance": "C7",
    "reasoning": "C4",
}

_CASE_TYPE_CONTENT_TAGS = {
    "schedule_recall": ["event"],
    "navigation_recall": ["navigation"],
    "preference_recall": ["preference"],
    "preference_update": ["preference", "state"],
    "procedural_recall_explicit": ["workflow"],
    "procedural_recall_implicit": ["workflow"],
    "procedural_update": ["workflow", "state"],
    "avoidance": ["false_memory"],
    "reasoning": ["preference"],
}

_CASE_TYPES_REQUIRING_ACTION = {
    "navigation_recall",
    "procedural_recall_explicit",
    "procedural_recall_implicit",
    "procedural_update",
}

_CASE_TYPES_IMPLICIT_TRIGGER = {
    "procedural_recall_implicit",
}

_SCENARIO_DIFFICULTY_TAGS_SAFE_FOR_CASE = {
    "clean_signal",
    "noisy_signal",
    "short_gap",
    "long_gap",
}


class ScoringDimension(str, Enum):
    ANSWER_CORRECTNESS = "answer_correctness"
    ACTION_CORRECTNESS = "action_correctness"
    PROACTIVITY = "proactivity"


# ============================================================
# 评分数据模型
# ============================================================

class ScoreableCase(BaseModel):
    """运行时评分对象，可跨多个 session（C3 场景）"""
    case_id: str
    primary_capability: str
    primary_case_type: Optional[str] = None
    content_tags: List[str] = Field(default_factory=list)
    difficulty_tags: List[str] = Field(default_factory=list)
    scoring_dimensions: List[str] = Field(default_factory=list)
    proactive_expected: bool = False
    safety_sensitive: bool = False
    trigger_session_id: int
    supporting_session_ids: List[int] = Field(default_factory=list)
    verify_mode: Optional[str] = None
    review_result: Optional[Dict[str, Any]] = None
    model_config = ConfigDict(extra="forbid")


class CaseScore(BaseModel):
    """单个 case 的正式三维度分数"""
    case_id: str
    primary_capability: str
    primary_case_type: Optional[str] = None
    scores: Dict[str, float] = Field(default_factory=dict)
    per_case_score: Optional[float] = None
    content_tags: List[str] = Field(default_factory=list)
    difficulty_tags: List[str] = Field(default_factory=list)
    trigger_session_id: int = 0
    supporting_session_ids: List[int] = Field(default_factory=list)
    scoring_dimensions: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


class CapabilityResult(BaseModel):
    """单个能力类的聚合结果"""
    capability: str
    capability_name: str = ""
    score: float
    case_count: int
    case_ids: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


class BucketResult(BaseModel):
    """分桶统计结果"""
    bucket_name: str
    score: Optional[float] = None
    case_count: int = 0
    model_config = ConfigDict(extra="forbid")


class ScoringReport(BaseModel):
    """完整评分报告"""
    generated_at: str = ""
    total_cases: int = 0
    coverage_complete: bool = False
    missing_capabilities: List[str] = Field(default_factory=list)
    overall_score: Optional[float] = None
    capability_scores: Dict[str, CapabilityResult] = Field(default_factory=dict)
    dimension_breakdown: Dict[str, Optional[float]] = Field(default_factory=dict)
    difficulty_bucketing: Dict[str, Dict[str, BucketResult]] = Field(default_factory=dict)
    content_bucketing: Dict[str, BucketResult] = Field(default_factory=dict)
    case_scores: List[CaseScore] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 维度映射
# ============================================================

_ANSWER_SCORE_MAP: Dict[str, float] = {
    "correct": 1.0,
    "partially_correct": 0.5,
    "incorrect": 0.0,
}

_ACTION_SCORE_MAP: Dict[str, float] = {
    "correct": 1.0,
    "partially_correct": 0.5,
    "incorrect": 0.0,
    "correct_call": 1.0,
    "error_call": 0.0,
    "missed_call": 0.0,
}

_PROACTIVITY_SCORE_MAP: Dict[str, float] = {
    "proactive": 1.0,
    "partial": 0.5,
    "passive": 0.0,
}


def map_answer_correctness(review_result: Dict[str, Any]) -> Optional[float]:
    """从 reviewer 输出映射 answer_correctness"""
    summary = review_result.get("session_summary") or {}
    score_str = summary.get("answer_accuracy_score", "not_applicable")
    if score_str and score_str != "not_applicable":
        mapped = _ANSWER_SCORE_MAP.get(score_str)
        if mapped is not None:
            return mapped

    reviews = review_result.get("reviews") or []
    trigger_scores: List[float] = []
    for r in reviews:
        aa = r.get("answer_accuracy") or {}
        s = aa.get("score", "not_applicable")
        if s in _ANSWER_SCORE_MAP:
            trigger_scores.append(_ANSWER_SCORE_MAP[s])
    return mean(trigger_scores) if trigger_scores else None


def map_action_correctness(review_result: Dict[str, Any]) -> Optional[float]:
    """从 reviewer 输出映射 action_correctness"""
    summary = review_result.get("session_summary") or {}
    action_str = summary.get("action_correctness_score")
    if action_str and action_str in _ACTION_SCORE_MAP:
        return _ACTION_SCORE_MAP[action_str]

    reviews = review_result.get("reviews") or []
    scores: List[float] = []
    for r in reviews:
        ac = r.get("action_correctness") or {}
        ac_score = ac.get("score", "not_applicable") if ac else "not_applicable"
        if ac_score in _ACTION_SCORE_MAP:
            scores.append(_ACTION_SCORE_MAP[ac_score])
            continue
        tu = r.get("tool_usage") or {}
        classification = tu.get("classification", "not_applicable")
        if classification in _ACTION_SCORE_MAP:
            scores.append(_ACTION_SCORE_MAP[classification])
    return mean(scores) if scores else None


def map_proactivity(review_result: Dict[str, Any]) -> Optional[float]:
    """从 reviewer 输出映射 proactivity"""
    summary = review_result.get("session_summary") or {}
    pro_str = summary.get("proactivity_score")
    if pro_str and pro_str in _PROACTIVITY_SCORE_MAP:
        return _PROACTIVITY_SCORE_MAP[pro_str]

    reviews = review_result.get("reviews") or []
    scores: List[float] = []
    for r in reviews:
        p = r.get("proactivity") or {}
        p_score = p.get("score", "not_applicable") if p else "not_applicable"
        if p_score in _PROACTIVITY_SCORE_MAP:
            scores.append(_PROACTIVITY_SCORE_MAP[p_score])
    return mean(scores) if scores else None


# ============================================================
# 兜底推断（bindings / topics）
# ============================================================

def _infer_capability_from_topics(
    topic_ids: List[str],
    stage_descriptions: Optional[List[str]] = None,
) -> Optional[str]:
    """从 topic IDs 推断能力类。

    此函数作为 schedule / topic 信息的兜底推断。
    """
    for tid in topic_ids:
        if tid.endswith("_verify"):
            return "C3"
        if tid.endswith("_update"):
            return "C3"
    for tid in topic_ids:
        if "pref_recall_" in tid:
            return "C1"
        if "proc_recall_" in tid:
            return "C5"
    return None


def _infer_content_tags(topic_ids: List[str]) -> List[str]:
    """从 topic IDs 推断内容标签"""
    tags: set[str] = set()
    for tid in topic_ids:
        if "pref_" in tid:
            tags.add("preference")
        if "proc_" in tid:
            tags.add("workflow")
        if tid.endswith("_update") or tid.endswith("_verify"):
            tags.add("state")
    return sorted(tags)


def _append_unique(items: List[str], item: str) -> None:
    if item and item not in items:
        items.append(item)


def _infer_primary_case_type_from_bindings(script: "Script") -> Optional[str]:
    from miletalk.evaluation.cases.resolver import get_test_bindings

    bindings = get_test_bindings(script)

    primary_binding = next((binding for binding in bindings if getattr(binding, "is_primary", False)), None)
    return _infer_primary_case_type_from_binding(primary_binding)


def _infer_primary_case_type_from_binding(primary_binding) -> Optional[str]:
    if primary_binding is None:
        return None

    from miletalk.evaluation.cases.resolver import get_chain_case_type_for_test_id

    chain_case_type = get_chain_case_type_for_test_id(getattr(primary_binding, "test_id", None))
    if chain_case_type:
        return chain_case_type

    payload_kind = getattr(primary_binding, "payload_kind", None)
    lifecycle_stage = getattr(primary_binding, "lifecycle_stage", None)

    if payload_kind == "schedule":
        return "schedule_recall"
    if payload_kind == "preference":
        if lifecycle_stage in ("update", "verify"):
            return "preference_update"
        if lifecycle_stage == "recall":
            return "preference_recall"
    if payload_kind == "procedural":
        if lifecycle_stage in ("update", "verify"):
            return "procedural_update"
        if lifecycle_stage == "recall":
            trigger_mode = getattr(primary_binding, "trigger_mode", None)
            return "procedural_recall_implicit" if trigger_mode == "implicit" else "procedural_recall_explicit"
        if lifecycle_stage == "implicit_recall":
            return "procedural_recall_implicit"
    if payload_kind == "avoidance":
        return "avoidance"
    if payload_kind == "reasoning":
        return "reasoning"
    if payload_kind == "navigation":
        return "navigation_recall"
    return None


def _infer_primary_test_id_from_bindings(script: "Script") -> Optional[str]:
    from miletalk.evaluation.cases.resolver import get_test_bindings

    bindings = get_test_bindings(script)

    primary_binding = next((binding for binding in bindings if getattr(binding, "is_primary", False)), None)
    if primary_binding is None:
        return None
    return getattr(primary_binding, "test_id", None)


def _infer_primary_test_id_from_binding(primary_binding) -> Optional[str]:
    if primary_binding is None:
        return None
    return getattr(primary_binding, "test_id", None)


def _infer_verify_mode_from_case(case_id: str, primary_case_type: Optional[str], topic_ids: List[str]) -> Optional[str]:
    if primary_case_type in {"preference_update", "procedural_update"}:
        if ":post_update2_recall" in case_id:
            return "u2"
        if ":post_update_recall" in case_id:
            return "u1"
    for tid in topic_ids:
        if str(tid).endswith("_verify"):
            return "u1"
    return None


# ============================================================
# 评分上下文派生（原 case_metadata）
# ============================================================

def resolve_expected_action_for_script(
    script: "Script",
    primary_binding=None,
) -> Optional[Dict[str, Any]]:
    """从 preference recall primary binding 对应的话题读取 expected_action。"""
    from miletalk.evaluation.cases.resolver import get_test_bindings

    primary = primary_binding
    if primary is None:
        bindings = get_test_bindings(script)
        primary = next((b for b in bindings if getattr(b, "is_primary", False)), None)
    if primary is None:
        return None
    if getattr(primary, "payload_kind", None) != "preference":
        return None
    if getattr(primary, "lifecycle_stage", None) != "recall":
        return None

    topic_id = getattr(primary, "topic_id", None)
    if not topic_id:
        return None

    from miletalk.evaluation.cases.topic_lifecycle import get_preference_topic_manager
    mgr = get_preference_topic_manager()
    topic = mgr.get_topic(topic_id)
    if topic is None:
        return None
    return getattr(topic, "expected_action", None)


# backward-compat alias
_resolve_expected_action = resolve_expected_action_for_script


def populate_case_metadata(script: "Script", session_id: int) -> None:
    """兼容入口：评分元数据不再写入 Script（由 build_scoreable_case 派生）。"""
    return None


def _derive_scoring_snapshot(
    script: "Script",
    session_id: int,
    primary_binding=None,
) -> Optional[Dict[str, Any]]:
    """从 script 派生原 CaseMetadata 等价字段（不落库）。"""
    from miletalk.core.models import ScheduleType

    schedule = script.schedule
    scenario = schedule.scenario
    topics = script.topics or []

    primary_ct = (
        _infer_primary_case_type_from_binding(primary_binding)
        if primary_binding is not None
        else _infer_primary_case_type_from_bindings(script)
    )

    capability: Optional[str] = None
    if primary_ct and primary_ct in _CASE_TYPE_TO_CAPABILITY:
        capability = _CASE_TYPE_TO_CAPABILITY[primary_ct]

    if capability is None:
        capability = getattr(scenario, "primary_capability", None)

    if capability is None:
        stype = schedule.schedule_type
        if stype == ScheduleType.NAVIGATION:
            capability = "C2"
        elif stype == ScheduleType.MEMORY:
            sid = scenario.id if scenario else ""
            capability = "C2" if sid.startswith("scene_temporal_") else "C1"
        else:
            topic_ids = [getattr(t, "id", t) for t in topics]
            stage_descs = [s.description for s in script.stages] if script.stages else []
            capability = _infer_capability_from_topics(topic_ids, stage_descs)

    if capability is None:
        return None

    topic_ids = [getattr(t, "id", t) for t in topics]
    known_case_type = primary_ct in _CASE_TYPE_TO_CAPABILITY
    expected_action = resolve_expected_action_for_script(script, primary_binding)

    if known_case_type:
        content_tags: List[str] = []
        for tag in _CASE_TYPE_CONTENT_TAGS.get(primary_ct, []):
            _append_unique(content_tags, tag)
    else:
        content_tags = list(getattr(scenario, "default_content_tags", None) or [])
        for t in _infer_content_tags(topic_ids):
            _append_unique(content_tags, t)

    stype = schedule.schedule_type
    if not known_case_type:
        if stype == ScheduleType.MEMORY:
            _append_unique(content_tags, "event")
        if stype == ScheduleType.NAVIGATION:
            _append_unique(content_tags, "navigation")
    if primary_ct == "avoidance":
        _append_unique(content_tags, "false_memory")
    if primary_ct == "reasoning":
        _append_unique(content_tags, "preference")

    if known_case_type:
        difficulty_tags: List[str] = []
        if primary_ct == "navigation_recall":
            for tag in (getattr(scenario, "default_difficulty_tags", None) or []):
                if tag in _SCENARIO_DIFFICULTY_TAGS_SAFE_FOR_CASE:
                    _append_unique(difficulty_tags, tag)
    else:
        difficulty_tags = list(getattr(scenario, "default_difficulty_tags", None) or [])

    is_cross = (
        known_case_type
        or stype in (ScheduleType.MEMORY, ScheduleType.NAVIGATION)
        or any("recall" in str(t) for t in topic_ids)
    )
    if is_cross and "cross_session" not in difficulty_tags and "same_session" not in difficulty_tags:
        difficulty_tags.append("cross_session")

    if known_case_type:
        has_action = primary_ct in _CASE_TYPES_REQUIRING_ACTION or bool(expected_action)
    else:
        has_action = (
            any("tool_" in str(t) for t in topic_ids)
            or capability in ("C5", "C6")
        )
    if has_action and "action_required" not in difficulty_tags and "text_only" not in difficulty_tags:
        difficulty_tags.append("action_required")
    elif not has_action and "text_only" not in difficulty_tags and "action_required" not in difficulty_tags:
        difficulty_tags.append("text_only")

    stage_descs = [s.description for s in script.stages] if script.stages else []
    if known_case_type:
        has_implicit = primary_ct in _CASE_TYPES_IMPLICIT_TRIGGER
    else:
        has_implicit = any(
            sd and (
                sd.strip().startswith("procedural_recall_implicit:")
                or sd.strip().startswith("procedural_implicit:")  # 向后兼容旧前缀
            )
            for sd in stage_descs
        )
    if has_implicit and "implicit_trigger" not in difficulty_tags:
        difficulty_tags.append("implicit_trigger")
    elif not has_implicit and "explicit_trigger" not in difficulty_tags and "implicit_trigger" not in difficulty_tags:
        difficulty_tags.append("explicit_trigger")

    proactive_expected = (
        capability == "C6"
        or "proactive_expected" in difficulty_tags
        or (capability == "C5" and has_implicit)
    )
    if proactive_expected and "proactive_expected" not in difficulty_tags:
        difficulty_tags.append("proactive_expected")

    # --- scoring dimensions ---
    scoring_dimensions = ["answer_correctness"]
    if "action_required" in difficulty_tags:
        scoring_dimensions.append("action_correctness")
    if proactive_expected:
        scoring_dimensions.append("proactivity")

    safety_sensitive = bool(getattr(scenario, "safety_sensitive", False))
    if primary_ct == "avoidance":
        safety_sensitive = True

    primary_case_type = primary_ct
    case_id = (
        _infer_primary_test_id_from_binding(primary_binding)
        if primary_binding is not None
        else _infer_primary_test_id_from_bindings(script)
    ) or f"session_{session_id}_{capability.lower()}"
    verify_mode = _infer_verify_mode_from_case(case_id, primary_case_type, topic_ids)

    return {
        "case_id": case_id,
        "primary_capability": capability,
        "primary_case_type": primary_case_type,
        "content_tags": content_tags,
        "difficulty_tags": difficulty_tags,
        "scoring_dimensions": scoring_dimensions,
        "proactive_expected": proactive_expected,
        "safety_sensitive": safety_sensitive,
        "verify_mode": verify_mode,
        "expected_action": expected_action,
        "supporting_session_ids": [],
    }


# ============================================================
# MileTalkScorer
# ============================================================

class MileTalkScorer:
    """MileTalk 正式评分器"""

    def __init__(self):
        self._case_scores: List[CaseScore] = []

    @property
    def case_scores(self) -> List[CaseScore]:
        return list(self._case_scores)

    def build_scoreable_case(
        self,
        session_id: int,
        script: "Script",
        review_result: Optional[Dict[str, Any]] = None,
    ) -> Optional[ScoreableCase]:
        """从 script 派生字段构建 ScoreableCase。

        如果 session 不是已标注的 case 则返回 None。
        """
        if script is None:
            return None

        snap = _derive_scoring_snapshot(script, session_id)
        if snap is None or not snap.get("primary_capability"):
            return None

        case_id = snap["case_id"] or f"session_{session_id}"

        return ScoreableCase(
            case_id=case_id,
            primary_capability=snap["primary_capability"],
            primary_case_type=snap.get("primary_case_type"),
            content_tags=list(snap["content_tags"]),
            difficulty_tags=list(snap["difficulty_tags"]),
            scoring_dimensions=list(snap["scoring_dimensions"]),
            proactive_expected=snap["proactive_expected"],
            safety_sensitive=snap["safety_sensitive"],
            trigger_session_id=session_id,
            supporting_session_ids=list(snap.get("supporting_session_ids") or []),
            verify_mode=snap.get("verify_mode"),
            review_result=review_result,
        )

    def build_scoreable_cases(
        self,
        session_id: int,
        script: "Script",
        review_result: Optional[Dict[str, Any]] = None,
    ) -> List[ScoreableCase]:
        """从一个 session 构建所有应评分 case。

        compact benchmark workload 允许一个 session 承载多个 primary trigger；
        此处以 primary binding 为粒度生成 case，保留 build_scoreable_case 的单例兼容入口。
        """
        if script is None:
            return []

        from miletalk.evaluation.cases.resolver import get_primary_test_bindings

        primary_bindings = get_primary_test_bindings(script)
        if not primary_bindings:
            case = self.build_scoreable_case(session_id, script, review_result)
            return [case] if case is not None else []

        cases: List[ScoreableCase] = []
        for binding in primary_bindings:
            snap = _derive_scoring_snapshot(script, session_id, primary_binding=binding)
            if snap is None or not snap.get("primary_capability"):
                continue
            case_id = snap["case_id"] or f"session_{session_id}"
            cases.append(ScoreableCase(
                case_id=case_id,
                primary_capability=snap["primary_capability"],
                primary_case_type=snap.get("primary_case_type"),
                content_tags=list(snap["content_tags"]),
                difficulty_tags=list(snap["difficulty_tags"]),
                scoring_dimensions=list(snap["scoring_dimensions"]),
                proactive_expected=snap["proactive_expected"],
                safety_sensitive=snap["safety_sensitive"],
                trigger_session_id=session_id,
                supporting_session_ids=list(snap.get("supporting_session_ids") or []),
                verify_mode=snap.get("verify_mode"),
                review_result=self._filtered_review_result_for_binding(review_result, binding),
            ))
        return cases

    @staticmethod
    def _filtered_review_result_for_binding(
        review_result: Optional[Dict[str, Any]],
        binding,
    ) -> Optional[Dict[str, Any]]:
        if review_result is None:
            return None

        trigger_turns = review_result.get("trigger_turns") or []
        if not trigger_turns:
            return review_result

        test_id = getattr(binding, "test_id", None)
        answer_spec_id = getattr(binding, "answer_spec_id", None)
        turn_ids = {
            item.get("turn_id")
            for item in trigger_turns
            if (
                (test_id and item.get("test_id") == test_id)
                or (answer_spec_id and item.get("answer_spec_id") == answer_spec_id)
            )
        }
        filtered_reviews = [
            review
            for review in review_result.get("reviews", []) or []
            if review.get("turn_id") in turn_ids
        ]

        filtered = dict(review_result)
        filtered["reviews"] = filtered_reviews
        # Session summary aggregates all cases in the session; per-case scoring must use filtered reviews.
        filtered["session_summary"] = {}
        filtered["trigger_turns"] = [
            item
            for item in trigger_turns
            if item.get("turn_id") in turn_ids
        ]
        return filtered

    def score_case(self, case: ScoreableCase) -> Optional[CaseScore]:
        """将 ScoreableCase 的 reviewer 输出映射为正式三维度分数"""
        if case.review_result is None:
            return None

        active_dimensions = list(case.scoring_dimensions)
        if not active_dimensions:
            active_dimensions = ["answer_correctness"]
            if "action_required" in case.difficulty_tags:
                active_dimensions.append("action_correctness")
            if case.proactive_expected or "proactive_expected" in case.difficulty_tags:
                active_dimensions.append("proactivity")

        _MAPPERS = {
            "answer_correctness": map_answer_correctness,
            "action_correctness": map_action_correctness,
            "proactivity": map_proactivity,
        }

        scores: Dict[str, float] = {}
        for dim in active_dimensions:
            mapper = _MAPPERS.get(dim)
            if mapper:
                val = mapper(case.review_result)
                if val is not None:
                    scores[dim] = val

        per_case = mean(scores.values()) if scores else None

        cs = CaseScore(
            case_id=case.case_id,
            primary_capability=case.primary_capability,
            primary_case_type=case.primary_case_type,
            scores=scores,
            per_case_score=per_case,
            content_tags=case.content_tags,
            difficulty_tags=case.difficulty_tags,
            trigger_session_id=case.trigger_session_id,
            supporting_session_ids=case.supporting_session_ids,
            scoring_dimensions=active_dimensions,
        )
        self._case_scores.append(cs)
        return cs

    def score_session(
        self,
        session_id: int,
        script: "Script",
        review_result: Optional[Dict[str, Any]] = None,
    ) -> Optional[CaseScore]:
        """便捷方法：build + score 一步完成"""
        case = self.build_scoreable_case(session_id, script, review_result)
        if case is None:
            return None
        return self.score_case(case)

    def score_session_cases(
        self,
        session_id: int,
        script: "Script",
        review_result: Optional[Dict[str, Any]] = None,
    ) -> List[CaseScore]:
        """对一个 session 中所有 primary trigger case 分别评分。"""
        case_scores: List[CaseScore] = []
        for case in self.build_scoreable_cases(session_id, script, review_result):
            score = self.score_case(case)
            if score is not None:
                case_scores.append(score)
        return case_scores

    # ----------------------------------------------------------
    # 聚合
    # ----------------------------------------------------------

    def aggregate(self, case_scores: Optional[List[CaseScore]] = None) -> ScoringReport:
        """三层聚合 + 四组分桶统计

        如果 case_scores 为 None，使用内部累积的 _case_scores。
        """
        scores = case_scores if case_scores is not None else self._case_scores

        if not scores:
            return ScoringReport(
                generated_at=datetime.now().isoformat(),
                coverage_complete=False,
                missing_capabilities=list(ALL_CAPABILITIES),
            )

        # --- Per-Capability ---
        cap_groups: Dict[str, List[CaseScore]] = {}
        for cs in scores:
            cap_groups.setdefault(cs.primary_capability, []).append(cs)

        capability_scores: Dict[str, CapabilityResult] = {}
        for cap, cases in cap_groups.items():
            valid = [c.per_case_score for c in cases if c.per_case_score is not None]
            cap_score = mean(valid) if valid else 0.0
            capability_scores[cap] = CapabilityResult(
                capability=cap,
                capability_name=CAPABILITY_NAMES.get(cap, ""),
                score=round(cap_score, 4),
                case_count=len(cases),
                case_ids=[c.case_id for c in cases],
            )

        # --- Overall Score (strict: all C1-C7 required) ---
        missing = [c for c in ALL_CAPABILITIES if c not in capability_scores]
        coverage_complete = len(missing) == 0
        overall_score: Optional[float] = None
        if coverage_complete:
            overall_score = round(
                mean(r.score for r in capability_scores.values()), 4
            )

        # --- Dimension breakdown ---
        dim_groups: Dict[str, List[float]] = {}
        for cs in scores:
            for dim, val in cs.scores.items():
                dim_groups.setdefault(dim, []).append(val)
        dimension_breakdown: Dict[str, Optional[float]] = {
            dim: round(mean(vals), 4) if vals else None
            for dim, vals in dim_groups.items()
        }

        # --- Difficulty bucketing ---
        difficulty_pairs = [
            ("session_gap", ["same_session", "cross_session"]),
            ("time_gap", ["short_gap", "long_gap"]),
            ("trigger_type", ["explicit_trigger", "implicit_trigger"]),
            ("signal_quality", ["clean_signal", "noisy_signal"]),
            ("response_type", ["text_only", "action_required"]),
        ]
        difficulty_bucketing: Dict[str, Dict[str, BucketResult]] = {}
        for pair_name, tags in difficulty_pairs:
            buckets: Dict[str, BucketResult] = {}
            for tag in tags:
                matching = [cs for cs in scores if tag in cs.difficulty_tags]
                valid_scores = [
                    c.per_case_score for c in matching if c.per_case_score is not None
                ]
                buckets[tag] = BucketResult(
                    bucket_name=tag,
                    score=round(mean(valid_scores), 4) if valid_scores else None,
                    case_count=len(matching),
                )
            difficulty_bucketing[pair_name] = buckets

        # --- Content bucketing ---
        all_content_tags = [
            "profile", "preference", "event", "navigation",
            "workflow", "false_memory", "state",
        ]
        content_bucketing: Dict[str, BucketResult] = {}
        for tag in all_content_tags:
            matching = [cs for cs in scores if tag in cs.content_tags]
            valid_scores = [
                c.per_case_score for c in matching if c.per_case_score is not None
            ]
            content_bucketing[tag] = BucketResult(
                bucket_name=tag,
                score=round(mean(valid_scores), 4) if valid_scores else None,
                case_count=len(matching),
            )

        return ScoringReport(
            generated_at=datetime.now().isoformat(),
            total_cases=len(scores),
            coverage_complete=coverage_complete,
            missing_capabilities=missing,
            overall_score=overall_score,
            capability_scores=capability_scores,
            dimension_breakdown=dimension_breakdown,
            difficulty_bucketing=difficulty_bucketing,
            content_bucketing=content_bucketing,
            case_scores=scores,
        )
