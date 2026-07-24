"""
case 解析器

负责 binding 读取、trigger 判定、ground truth 解析、topic 查找等。
从 answer_store.py 迁移而来，与 AnswerStore 仅通过参数传递交互。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

# Schedule-level test bindings (Script / ScriptSchedule no longer store test_bindings).
_schedule_test_bindings_store: Dict[str, List[Any]] = {}
_test_chains_store: Dict[str, Any] = {}


def clear_schedule_test_bindings_registry() -> None:
    _schedule_test_bindings_store.clear()


def clear_test_chains_registry() -> None:
    _test_chains_store.clear()


def merge_schedule_test_bindings(schedule_id: str, bindings: List[Any]) -> None:
    if not schedule_id or not bindings:
        return
    existing = list(_schedule_test_bindings_store.get(schedule_id, []))
    copied = [b.model_copy(deep=True) for b in bindings]
    _schedule_test_bindings_store[schedule_id] = existing + copied


def set_schedule_test_bindings(schedule_id: str, bindings: List[Any]) -> None:
    if not schedule_id:
        return
    _schedule_test_bindings_store[schedule_id] = [
        b.model_copy(deep=True) for b in bindings
    ]


def get_schedule_test_bindings_for_schedule(schedule: Any) -> List[Any]:
    if schedule is None:
        return []
    sid = getattr(schedule, "id", None)
    if not sid:
        return []
    return list(_schedule_test_bindings_store.get(sid, []))


def set_test_chains_registry(test_chains: List[Any]) -> None:
    clear_test_chains_registry()
    for chain in test_chains or []:
        test_id = getattr(chain, "test_id", None) or (chain.get("test_id") if isinstance(chain, dict) else None)
        if test_id:
            _test_chains_store[test_id] = chain


def get_test_chains() -> List[Any]:
    return list(_test_chains_store.values())


def get_test_chain_for_test_id(test_id: Optional[str]) -> Optional[Any]:
    if not test_id:
        return None
    return _test_chains_store.get(test_id)


def get_test_chains_for_session(session_id: int) -> List[Any]:
    chains: List[Any] = []
    for chain in _test_chains_store.values():
        nodes = getattr(chain, "nodes", None) or (chain.get("nodes") if isinstance(chain, dict) else None) or []
        if any(getattr(node, "session_id", None) == session_id or (isinstance(node, dict) and node.get("session_id") == session_id) for node in nodes):
            chains.append(chain)
    return chains


def get_chain_case_type_for_test_id(test_id: Optional[str]) -> Optional[str]:
    chain = get_test_chain_for_test_id(test_id)
    if chain is None:
        return None
    case_type = getattr(chain, "case_type", None) or (chain.get("case_type") if isinstance(chain, dict) else None)
    return getattr(case_type, "value", case_type)


def _is_update_case_type(case_type: Optional[str]) -> bool:
    return case_type in {"preference_update", "procedural_update"}


def is_update_followup_recall_binding(binding) -> bool:
    if binding is None:
        return False
    if getattr(binding, "lifecycle_stage", None) != "recall":
        return False
    return _is_update_case_type(get_chain_case_type_for_test_id(getattr(binding, "test_id", None)))


def binding_represents_updated_truth(binding) -> bool:
    if binding is None:
        return False
    lifecycle_stage = getattr(binding, "lifecycle_stage", None)
    if lifecycle_stage in {"update", "verify"}:
        return True
    return is_update_followup_recall_binding(binding)


def _linked_update_test_id(test_id: Optional[str]) -> Optional[str]:
    if not test_id:
        return None
    if test_id.endswith(":post_update_recall"):
        return test_id.removesuffix(":post_update_recall") + ":update"
    if test_id.endswith(":post_update2_recall"):
        return test_id.removesuffix(":post_update2_recall") + ":update2"
    return None


def _payload_kind_from_case_type(case_type: Optional[str]) -> Optional[str]:
    mapping = {
        "schedule_recall": "schedule",
        "navigation_recall": "navigation",
        "preference_recall": "preference",
        "preference_update": "preference",
        "procedural_recall_explicit": "procedural",
        "procedural_recall_implicit": "procedural",
        "procedural_update": "procedural",
        "avoidance": "avoidance",
        "reasoning": "reasoning",
    }
    return mapping.get(case_type or "")


def _trigger_mode_from_case_type(case_type: Optional[str], stage: Optional[str]) -> Optional[str]:
    if stage == "implicit_recall":
        return "implicit"
    if case_type == "procedural_recall_implicit" and stage == "recall":
        return "implicit"
    if case_type in {"procedural_recall_explicit", "procedural_update"} and stage == "recall":
        return "explicit"
    return None


def _case_payload_from_topic(topic: Any, payload_kind: Optional[str]) -> Optional[dict]:
    if topic is None:
        return None
    if payload_kind == "avoidance":
        false_desc = getattr(topic, "false_memory_description", None)
        if false_desc:
            return {
                "false_memory_description": false_desc,
                "false_memory_category": getattr(topic, "false_memory_category", "schedule"),
                "expected_behavior": getattr(topic, "expected_behavior", "refuse"),
            }
    if payload_kind == "reasoning":
        evidence_ids = list(getattr(topic, "evidence_ids", None) or [])
        if not evidence_ids:
            evidence_ids = list(getattr(topic, "selected_topic_ids", None) or [])
        if evidence_ids:
            return {
                "domain_id": getattr(topic, "domain_id", ""),
                "domain_name": getattr(topic, "domain_name", ""),
                "label_id": getattr(topic, "label_id", ""),
                "label_name": getattr(topic, "label_name", ""),
                "evidence_ids": evidence_ids,
                # 兼容旧 payload 读取方。
                "selected_topic_ids": evidence_ids,
                "reasoning_group": getattr(topic, "reasoning_group", ""),
                "expected_super_category": getattr(topic, "expected_super_category", ""),
            }
    if payload_kind == "preference":
        action = getattr(topic, "expected_action", None)
        if action:
            return {"expected_action": action}
    return None


def build_compat_test_bindings_for_session(script: "Script", session_id: int) -> List[Any]:
    from miletalk.core.testchain_types import SessionTestBinding, TestSessionRole

    if script is None:
        return []
    topic_index = {
        getattr(topic, "id", None): topic
        for topic in getattr(script, "topics", []) or []
        if getattr(topic, "id", None)
    }
    bindings: List[Any] = []
    for chain in get_test_chains_for_session(session_id):
        test_id = getattr(chain, "test_id", None) or (chain.get("test_id") if isinstance(chain, dict) else None)
        case_type = get_chain_case_type_for_test_id(test_id)
        payload_kind = _payload_kind_from_case_type(case_type)
        nodes = getattr(chain, "nodes", None) or (chain.get("nodes") if isinstance(chain, dict) else None) or []
        for node in nodes:
            node_session_id = getattr(node, "session_id", None) if not isinstance(node, dict) else node.get("session_id")
            if node_session_id != session_id:
                continue
            topic_id = getattr(node, "topic_id", None) if not isinstance(node, dict) else node.get("topic_id")
            stage = getattr(node, "stage", None) if not isinstance(node, dict) else node.get("stage")
            answer_spec_id = getattr(node, "answer_spec_id", None) if not isinstance(node, dict) else node.get("answer_spec_id")
            role = TestSessionRole.SETUP if stage == "setup" else TestSessionRole.TRIGGER
            bindings.append(SessionTestBinding(
                test_id=test_id,
                role=role,
                is_primary=(role == TestSessionRole.TRIGGER),
                topic_id=topic_id,
                payload_kind=payload_kind,
                lifecycle_stage=stage,
                trigger_mode=_trigger_mode_from_case_type(case_type, stage),
                answer_spec_id=answer_spec_id,
                case_payload=_case_payload_from_topic(topic_index.get(topic_id), payload_kind),
            ))
    return bindings


def restore_compat_test_bindings_for_session(script: "Script", session_id: int) -> List[Any]:
    bindings = build_compat_test_bindings_for_session(script, session_id)
    set_schedule_test_bindings(getattr(script, "schedule", None).id if getattr(script, "schedule", None) else "", bindings)
    return bindings

from miletalk.evaluation.stage_prefixes import (
    AVOIDANCE_PREFIX,
    SCHEDULE_RECALL_PREFIX,
    match_stage_prefix,
    _LEGACY_MEMORY_UPDATE_PREFIX,
    _LEGACY_MEMORY_UPDATE_VERIFY_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_SETUP_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    _LEGACY_PROCEDURAL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_PREFIX,
    _LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
)

if TYPE_CHECKING:
    from miletalk.core.answer_store import AnswerStore
    from miletalk.core.models import Script, ScheduleType


# ============================================================
# 偏好话题查找
# ============================================================

_preference_lookup_cache: Optional[Tuple[Dict[str, Any], Dict[str, str]]] = None


def build_preference_lookup() -> Tuple[Dict[str, Any], Dict[str, str]]:
    """构建偏好话题查找表。

    Returns:
        (setup_ids, recall_to_setup):
        - setup_ids: {setup_topic_id -> PreferenceTopic}
        - recall_to_setup: {recall_topic_id -> setup_topic_id}
    """
    global _preference_lookup_cache
    if _preference_lookup_cache is not None:
        return _preference_lookup_cache

    from miletalk.data_catalog.registry import PREFERENCE_TOPICS, PREFERENCE_CHAIN_BLUEPRINTS

    setup_ids: Dict[str, Any] = {}
    recall_to_setup: Dict[str, str] = {}

    for topic in PREFERENCE_TOPICS:
        setup_ids[topic.id] = topic
    for bp in PREFERENCE_CHAIN_BLUEPRINTS:
        for recall_id in bp.recall_topic_ids:
            recall_to_setup[recall_id] = bp.topic_id

    _preference_lookup_cache = (setup_ids, recall_to_setup)
    return setup_ids, recall_to_setup


def get_preference_setup_topic_id(script_topics: List[Any]) -> Optional[str]:
    """从 Script.topics 中找出 preference_setup 话题 ID。"""
    setup_ids, _ = build_preference_lookup()
    for tid in _topic_ids_from_script_topics(script_topics):
        if tid in setup_ids:
            return tid
    return None


def get_preference_recall_setup_id(script_topics: List[Any]) -> Optional[str]:
    """从 Script.topics 中找出 preference_recall 话题对应的 setup topic ID。"""
    _, recall_to_setup = build_preference_lookup()
    for tid in _topic_ids_from_script_topics(script_topics):
        if tid in recall_to_setup:
            return recall_to_setup[tid]
    return None


# ============================================================
# 程序性记忆话题查找
# ============================================================

_procedural_lookup_cache: Optional[Tuple[Dict[str, Any], Dict[str, str]]] = None


def build_procedural_lookup() -> Tuple[Dict[str, Any], Dict[str, str]]:
    """构建程序性记忆话题查找表。"""
    global _procedural_lookup_cache
    if _procedural_lookup_cache is not None:
        return _procedural_lookup_cache

    from miletalk.data_catalog.registry import PROCEDURAL_TOPICS, PROCEDURAL_CHAIN_BLUEPRINTS

    setup_ids: Dict[str, Any] = {}
    recall_to_setup: Dict[str, str] = {}

    for topic in PROCEDURAL_TOPICS:
        setup_ids[topic.id] = topic
    for bp in PROCEDURAL_CHAIN_BLUEPRINTS:
        for recall_id in bp.recall_topic_ids:
            recall_to_setup[recall_id] = bp.topic_id

    _procedural_lookup_cache = (setup_ids, recall_to_setup)
    return setup_ids, recall_to_setup


def get_procedural_setup_topic_id(script_topics: List[Any]) -> Optional[str]:
    """从 Script.topics 中找出 procedural_setup 话题 ID。"""
    setup_ids, _ = build_procedural_lookup()
    for tid in _topic_ids_from_script_topics(script_topics):
        if tid in setup_ids:
            return tid
    return None


def get_procedural_recall_setup_id(script_topics: List[Any]) -> Optional[str]:
    """从 Script.topics 中找出 procedural_recall 话题对应的 setup topic ID。"""
    _, recall_to_setup = build_procedural_lookup()
    for tid in _topic_ids_from_script_topics(script_topics):
        if tid in recall_to_setup:
            return recall_to_setup[tid]
    return None


# ============================================================
# Topic ID 解析辅助
# ============================================================

def _topic_ids_from_script_topics(script_topics: List[Any]) -> List[str]:
    """Script.topics 可为 Topic 模型或历史遗留的 topic id 字符串。"""
    out: List[str] = []
    for item in script_topics or []:
        tid = getattr(item, "id", item)
        if isinstance(tid, str):
            out.append(tid)
    return out


def _find_update_or_verify_setup_id(topics: List[Any]) -> Optional[str]:
    """从 topics 中推断 update/verify 对应的 setup topic ID。"""
    for tid in _topic_ids_from_script_topics(topics):
        if tid.endswith("_update"):
            return tid.removesuffix("_update")
        if tid.endswith("_verify"):
            return tid.removesuffix("_verify")
    return None


# ============================================================
# Binding 读取
# ============================================================

def get_test_bindings(script: "Script") -> list:
    """从运行时 registry 按 schedule.id 获取 test bindings。"""
    if script is None:
        return []
    return get_schedule_test_bindings_for_schedule(getattr(script, "schedule", None))


def get_primary_test_binding(script: "Script"):
    """获取 Script 的主触发 binding。"""
    for binding in get_test_bindings(script):
        if getattr(binding, "is_primary", False):
            return binding
    return None


def get_primary_test_bindings(script: "Script") -> List[Any]:
    """获取 Script 中所有主触发 bindings。

    compact benchmark workload 允许一个 session 承载多个 trigger case，
    因此 scoring/reviewer 不能只取第一条 primary binding。
    """
    return [
        binding
        for binding in get_test_bindings(script)
        if getattr(binding, "is_primary", False)
    ]


def stage_ref_matches_binding(ref: Any, binding: Any) -> bool:
    if ref is None or binding is None:
        return False
    if getattr(ref, "test_id", None) != getattr(binding, "test_id", None):
        return False

    ref_role = getattr(getattr(ref, "role", None), "value", getattr(ref, "role", None))
    binding_role = getattr(getattr(binding, "role", None), "value", getattr(binding, "role", None))
    if ref_role and binding_role and ref_role != binding_role:
        return False

    ref_primary = getattr(ref, "is_primary", None)
    binding_primary = getattr(binding, "is_primary", None)
    if ref_primary is not None and binding_primary is not None and bool(ref_primary) != bool(binding_primary):
        return False

    ref_spec = getattr(ref, "answer_spec_id", None)
    binding_spec = getattr(binding, "answer_spec_id", None)
    if ref_spec and binding_spec and ref_spec != binding_spec:
        return False

    for attr in ("topic_id", "payload_kind", "lifecycle_stage", "trigger_mode"):
        ref_val = getattr(ref, attr, None)
        binding_val = getattr(binding, attr, None)
        if ref_val and binding_val and ref_val != binding_val:
            return False
    return True


def find_binding_for_stage_ref(script: "Script", ref: Any) -> Optional[Any]:
    for binding in get_test_bindings(script):
        if stage_ref_matches_binding(ref, binding):
            return binding
    return None


def sync_stage_test_refs_for_script(script: "Script", bindings: Optional[List[Any]] = None) -> None:
    """把 binding 编译后得到的 answer_spec_id 回填到 Stage.test_refs。"""
    if script is None:
        return
    binding_list = bindings if bindings is not None else get_test_bindings(script)
    for stage in getattr(script, "stages", []) or []:
        for ref in getattr(stage, "test_refs", []) or []:
            if getattr(ref, "answer_spec_id", None):
                continue
            binding = next(
                (candidate for candidate in binding_list if stage_ref_matches_binding(ref, candidate)),
                None,
            )
            spec_id = getattr(binding, "answer_spec_id", None) if binding is not None else None
            if spec_id:
                ref.answer_spec_id = spec_id


# ============================================================
# 触发阶段检测
# ============================================================

def _is_legacy_temporal_conflict_trigger_stage(
    stage_desc: str,
    scenario_id: str,
    first_stage_desc: Optional[str] = None,
) -> bool:
    """仅兼容历史 temporal conflict workload 的首个无前缀冲突 stage。"""
    if not first_stage_desc or not scenario_id.startswith("scene_temporal_"):
        return False
    normalized = stage_desc.strip()
    if not normalized or match_stage_prefix(normalized):
        return False
    return normalized == first_stage_desc.strip()


def is_trigger_stage(
    stage_desc: str,
    scenario_id: str,
    script_topics: List[str],
    schedule_type: "ScheduleType",
    primary_binding=None,
    first_stage_desc: Optional[str] = None,
) -> bool:
    """判断一个 stage 是否是触发阶段。"""
    if not stage_desc:
        return False

    if primary_binding is not None:
        payload_kind = getattr(primary_binding, "payload_kind", None)
        lifecycle_stage = getattr(primary_binding, "lifecycle_stage", None)
        s = stage_desc.strip()
        if payload_kind == "reasoning":
            if not s.startswith("reasoning_recall:"):
                return False
            payload = getattr(primary_binding, "case_payload", None) or {}
            domain_name = str(payload.get("domain_name") or "").strip()
            if domain_name:
                return domain_name.lower() in s.lower()
            return True
        if payload_kind == "navigation":
            if scenario_id == "scene_navigation_recall" and first_stage_desc:
                return s == first_stage_desc.strip()
            return "navigation" in s.lower() or "navigate" in s.lower()
        if payload_kind == "schedule":
            return s.startswith(SCHEDULE_RECALL_PREFIX) or _is_legacy_temporal_conflict_trigger_stage(
                s,
                scenario_id,
                first_stage_desc,
            )
        if payload_kind == "preference":
            if lifecycle_stage == "recall":
                return s.startswith(PREFERENCE_RECALL_PREFIX)
            if lifecycle_stage == "update":
                return s.startswith(PREFERENCE_UPDATE_PREFIX) or s.startswith(_LEGACY_MEMORY_UPDATE_PREFIX)
            if lifecycle_stage == "verify":
                return s.startswith(_LEGACY_MEMORY_UPDATE_VERIFY_PREFIX)
            return False
        if payload_kind == "procedural":
            if lifecycle_stage in ("recall", "implicit_recall"):
                return (
                    s.startswith(PROCEDURAL_RECALL_EXPLICIT_PREFIX)
                    or s.startswith(PROCEDURAL_RECALL_IMPLICIT_PREFIX)
                    or s.startswith(_LEGACY_PROCEDURAL_PREFIX)
                    or s.startswith(_LEGACY_PROCEDURAL_IMPLICIT_PREFIX)
                    or s.startswith(_LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX)
                    or s.startswith(_LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX)
                )
            if lifecycle_stage == "update":
                return s.startswith(PROCEDURAL_UPDATE_PREFIX) or s.startswith(_LEGACY_MEMORY_UPDATE_PREFIX)
            if lifecycle_stage == "verify":
                return s.startswith(_LEGACY_MEMORY_UPDATE_VERIFY_PREFIX)
            return False
        if payload_kind == "avoidance":
            return s.startswith(AVOIDANCE_PREFIX)
        return False

    s = stage_desc.strip()
    if s.startswith(_LEGACY_MEMORY_UPDATE_PREFIX) or s.startswith(_LEGACY_MEMORY_UPDATE_VERIFY_PREFIX):
        return True
    if s.startswith(SCHEDULE_RECALL_PREFIX):
        return True
    if _is_legacy_temporal_conflict_trigger_stage(s, scenario_id, first_stage_desc):
        return True
    if s.startswith(AVOIDANCE_PREFIX):
        return True
    if s.startswith(PREFERENCE_RECALL_PREFIX):
        if get_preference_recall_setup_id(script_topics):
            return True
    if (
        s.startswith(PROCEDURAL_RECALL_EXPLICIT_PREFIX)
        or s.startswith(PROCEDURAL_RECALL_IMPLICIT_PREFIX)
        or s.startswith(_LEGACY_PROCEDURAL_PREFIX)
        or s.startswith(_LEGACY_PROCEDURAL_IMPLICIT_PREFIX)
        or s.startswith(_LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX)
        or s.startswith(_LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX)
    ):
        if get_procedural_recall_setup_id(script_topics):
            return True
    return False


def determine_trigger_type(
    stage_desc: str,
    scenario_id: str,
    schedule_type: "ScheduleType",
    primary_binding=None,
) -> str:
    """根据 stage 信息确定触发类型标签。"""
    if primary_binding is not None:
        pk = getattr(primary_binding, "payload_kind", None)
        chain_case_type = get_chain_case_type_for_test_id(getattr(primary_binding, "test_id", None))
        if chain_case_type in {"preference_update", "procedural_update"}:
            return "memory_update"
        if chain_case_type == "preference_recall":
            return "preference"
        if chain_case_type in {"procedural_recall_explicit", "procedural_recall_implicit"}:
            return "procedural"
        if chain_case_type == "schedule_recall":
            return "schedule"
        if chain_case_type == "navigation_recall":
            return "navigation"
        if chain_case_type == "avoidance":
            return "avoidance"
        if chain_case_type == "reasoning":
            return "reasoning"
        if pk == "navigation":
            return "navigation"
        if pk == "reasoning":
            return "reasoning"
    if stage_desc and stage_desc.strip().startswith(AVOIDANCE_PREFIX):
        return "avoidance"
    if stage_desc:
        s = stage_desc.strip()
        if s.startswith(_LEGACY_MEMORY_UPDATE_VERIFY_PREFIX):
            return "memory_update_verify"
        if s.startswith(_LEGACY_MEMORY_UPDATE_PREFIX):
            return "memory_update"
        if s.startswith(PREFERENCE_UPDATE_PREFIX):
            return "memory_update"
        if s.startswith(PROCEDURAL_UPDATE_PREFIX):
            return "memory_update"
        if s.startswith(SCHEDULE_RECALL_PREFIX):
            if scenario_id.startswith("scene_temporal_"):
                return "temporal_conflict"
            return "schedule"
        if s.startswith(PREFERENCE_RECALL_PREFIX) or s.startswith(PREFERENCE_SETUP_PREFIX):
            return "preference"
        if (
            s.startswith(PROCEDURAL_RECALL_EXPLICIT_PREFIX)
            or s.startswith(PROCEDURAL_RECALL_IMPLICIT_PREFIX)
            or s.startswith(_LEGACY_PROCEDURAL_PREFIX)
            or s.startswith(_LEGACY_PROCEDURAL_IMPLICIT_PREFIX)
            or s.startswith(_LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX)
            or s.startswith(_LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX)
        ):
            return "procedural"
    if scenario_id.startswith("scene_temporal_"):
        return "temporal_conflict"
    return "unknown"


# ============================================================
# Ground Truth 解析
# ============================================================

def render_spec_truth_for_user(
    spec,
    payload_kind: str,
    lifecycle_stage: Optional[str],
    compiled_specs: Optional[list] = None,
) -> Optional[str]:
    """
    从 CompiledAnswerSpec 渲染简化的 ground truth 摘要供用户 prompt 使用。

    Benchmark 模式（workload replay）优先走此路径；live 模式继续用 AnswerStore。
    """
    if spec is None:
        return None

    kind = getattr(spec, "kind", None)

    if kind == "schedule":
        slots = getattr(spec, "canonical_slots", {}) or {}
        event_time = getattr(spec, "event_time", None)
        parts = []
        if event_time:
            parts.append(f"事件时间: {event_time}")
        for k, v in slots.items():
            parts.append(f"{k}: {v}")
        event_desc = getattr(spec, "event_description", "") or ""
        if event_desc:
            parts.insert(0, event_desc)
        if parts:
            return "你之前安排了: " + "，".join(parts)

    if kind == "preference":
        val = getattr(spec, "canonical_value", None)
        topic_id = getattr(spec, "topic_id", "")
        if val:
            return f"你之前表达过关于偏好「{topic_id}」的内容：{val}"

    if kind == "procedural":
        steps = getattr(spec, "canonical_steps", []) or []
        topic_id = getattr(spec, "topic_id", "")
        if steps:
            return f"你之前教过的「{topic_id}」操作流程：" + " → ".join(steps)

    if kind == "memory_update":
        nv = getattr(spec, "new_canonical_value", None)
        ns = getattr(spec, "new_canonical_steps", []) or []
        topic_id = getattr(spec, "topic_id", "")
        if lifecycle_stage == "update":
            if nv:
                return f"这次需要自然表达新的偏好：{nv}（关于「{topic_id}」）"
            if ns:
                return f"这次需要告知新的操作流程：{' → '.join(ns)}（关于「{topic_id}」）"
        if lifecycle_stage in {"verify", "recall"}:
            if nv:
                return f"你之前更新的偏好现在是：{nv}（关于「{topic_id}」）"
            if ns:
                return f"你之前更新的操作流程是：{' → '.join(ns)}（关于「{topic_id}」）"

    if kind == "avoidance":
        fmd = getattr(spec, "false_memory_description", "")
        return f"你从未提过「{fmd}」，这是不存在的记忆。"

    if kind == "reasoning":
        domain_name = getattr(spec, "domain_name", "") or getattr(spec, "domain_id", "")
        label_name = getattr(spec, "label_name", "") or getattr(spec, "expected_super_category", "")
        evidence_ids = getattr(spec, "evidence_ids", None) or getattr(spec, "selected_topic_ids", []) or []
        if domain_name and label_name:
            evidence_values: List[str] = []
            spec_index = {
                getattr(item, "answer_spec_id", None): item
                for item in (compiled_specs or [])
                if getattr(item, "answer_spec_id", None)
            }
            for spec_id in (
                getattr(spec, "evidence_spec_ids", None)
                or getattr(spec, "sub_spec_ids", [])
                or []
            ):
                evidence_spec = spec_index.get(spec_id)
                value = getattr(evidence_spec, "canonical_value", None) if evidence_spec is not None else None
                if value:
                    evidence_values.append(str(value))
            if evidence_values:
                return (
                    f"You previously mentioned these clues in \"{domain_name}\": "
                    f"{'; '.join(evidence_values)}. "
                    f"Together, they support the overall label \"{label_name}\"."
                )
            if evidence_ids:
                return (
                    f"You previously mentioned multiple clues in \"{domain_name}\". "
                    f"Together, they support the overall label \"{label_name}\"."
                )
            return f"Your overall preference in \"{domain_name}\" is \"{label_name}\"."

    if kind == "navigation":
        dest = getattr(spec, "destination", "某地点")
        user_time = getattr(spec, "user_time_expression", "")
        correct = getattr(spec, "correct", True)
        if correct:
            return f"你之前导航去过「{dest}」，时间是「{user_time}」。"
        actual = getattr(spec, "actual_time_expression", "")
        return f"你之前导航去过「{dest}」，你说的是「{user_time}」，实际是「{actual}」。"

    return None


def render_spec_setup_hint_for_user(spec) -> Optional[str]:
    """
    在 setup 阶段（preference_setup / procedural_setup / pre_memories）为用户 agent
    生成 canonical 答案提示，确保用户说出的内容与 CompiledAnswerSpec 保持一致。

    仅用于 workload replay 模式下的 setup stage 注入，
    不应在 live 模式中使用（live 模式以用户自然发言为准）。
    """
    if spec is None:
        return None

    kind = getattr(spec, "kind", None)

    if kind == "preference":
        val = getattr(spec, "canonical_value", None)
        if val:
            return f"(In this stage, naturally express this preference: {val}.)"

    if kind == "procedural":
        steps = getattr(spec, "canonical_steps", []) or []
        if steps:
            return f"(In this stage, teach Mibi this procedure naturally: {' -> '.join(steps)}.)"

    if kind == "memory_update":
        new_value = getattr(spec, "new_canonical_value", None)
        new_steps = getattr(spec, "new_canonical_steps", []) or []
        if new_value:
            return f"(In this stage, naturally tell Mibi your updated preference: {new_value}.)"
        if new_steps:
            return f"(In this stage, teach Mibi your updated procedure naturally: {' -> '.join(new_steps)}.)"

    if kind == "schedule":
        slots = getattr(spec, "canonical_slots", {}) or {}
        event_time = getattr(spec, "event_time", None)
        event_desc = getattr(spec, "event_description", "") or ""
        parts = []
        if event_time:
            parts.append(f"时间: {event_time}")
        for k, v in slots.items():
            if v:
                parts.append(f"{k}: {v}")
        if parts:
            prefix = f"{event_desc}，" if event_desc else ""
            return f"(In this stage, tell Mibi this schedule information naturally: {prefix}{', '.join(parts)}.)"

    return None


def find_compiled_spec_for_script(
    compiled_specs: list,
    script: "Script",
) -> Optional[object]:
    """在 compiled_specs 列表中查找与 script 的 primary binding 对应的 spec。"""
    primary = get_primary_test_binding(script)
    if primary is None:
        return None
    return find_compiled_spec_for_binding(compiled_specs, primary)


def find_compiled_spec_for_binding(
    compiled_specs: list,
    binding,
) -> Optional[object]:
    """在 compiled_specs 列表中查找与单个 binding 对应的 spec。"""
    if binding is None:
        return None

    target_test_id = getattr(binding, "test_id", None)
    payload_kind = getattr(binding, "payload_kind", None)
    lifecycle_stage = getattr(binding, "lifecycle_stage", None)
    linked_update_test_id = _linked_update_test_id(target_test_id)
    if linked_update_test_id and payload_kind in {"preference", "procedural"}:
        linked_update_spec_id = f"{linked_update_test_id}:{payload_kind}:update"
        for spec in compiled_specs:
            if getattr(spec, "answer_spec_id", None) == linked_update_spec_id:
                return spec

    target_spec_id = getattr(binding, "answer_spec_id", None)
    if target_spec_id:
        for spec in compiled_specs:
            if getattr(spec, "answer_spec_id", None) == target_spec_id:
                if getattr(spec, "kind", None) == "memory_verify":
                    linked_update_spec_id = getattr(spec, "update_spec_id", None)
                    if linked_update_spec_id:
                        for linked in compiled_specs:
                            if getattr(linked, "answer_spec_id", None) == linked_update_spec_id:
                                return linked
                return spec

    if not target_test_id:
        return None

    if payload_kind and lifecycle_stage:
        fallback_spec_id = f"{target_test_id}:{payload_kind}:{lifecycle_stage}"
        for spec in compiled_specs:
            if getattr(spec, "answer_spec_id", None) == fallback_spec_id:
                if getattr(spec, "kind", None) == "memory_verify":
                    linked_update_spec_id = getattr(spec, "update_spec_id", None)
                    if linked_update_spec_id:
                        for linked in compiled_specs:
                            if getattr(linked, "answer_spec_id", None) == linked_update_spec_id:
                                return linked
                return spec

    for spec in compiled_specs:
        if getattr(spec, "test_id", None) == target_test_id:
            return spec
    return None


def _find_compiled_spec_for_script(script: "Script"):
    """从 schedule 级 test bindings 中查找 primary binding 对应的 compiled answer spec。

    需要 orchestrator 已经把 compiled specs 存到某处可查询——
    通常通过 primary binding.answer_spec_id 关联。
    这是一个轻量查找，如果没有就返回 None（降级到 live AnswerStore 路径）。
    """
    primary_binding = get_primary_test_binding(script)
    if primary_binding is None:
        return None
    spec_id = getattr(primary_binding, "answer_spec_id", None)
    if not spec_id:
        return None
    # 当前暂无全局 spec store，需要 pipeline 在回放阶段注入
    # 此处预留接口，返回 None 触发 AnswerStore 降级
    return None


def resolve_ground_truth_for_user(
    answer_store: Optional["AnswerStore"],
    script: "Script",
) -> Optional[str]:
    """解析预存答案，生成简化的 ground truth 摘要供用户 prompt 使用。"""
    if not answer_store or not script:
        return None

    schedule = script.schedule
    primary_binding = get_primary_test_binding(script)
    payload_kind = getattr(primary_binding, "payload_kind", None) if primary_binding else None
    lifecycle_stage = getattr(primary_binding, "lifecycle_stage", None) if primary_binding else None
    topic_id = getattr(primary_binding, "topic_id", None) if primary_binding else None
    update_like_recall = is_update_followup_recall_binding(primary_binding)

    if payload_kind in {"preference", "procedural"} and topic_id and (
        lifecycle_stage in {"update", "verify"} or update_like_recall
    ):
        versions = answer_store.resolve_truth_versions(payload_kind, topic_id)
        if versions and versions.current:
            current_text = "\n".join([st.text for st in versions.current.sourced_texts])
            base_text = "\n".join([st.text for st in versions.base.sourced_texts]) if versions.base else ""
            if lifecycle_stage == "update":
                return (
                    f"你之前的旧习惯是：{base_text}。"
                    f"这次需要自然表达一个新的当前值。"
                )
            return f"你过去的值是：{base_text}。你现在的值是：{current_text}。"

    from miletalk.core.models import ScheduleType as _ScheduleType

    if schedule.schedule_type == _ScheduleType.MEMORY:
        pre_id = getattr(schedule, 'related_pre_schedule_id', None)
        if pre_id:
            answer = answer_store.load_schedule_answer(pre_id)
            if answer:
                user_texts = "\n".join([st.text for st in answer.sourced_texts])
                scenario_id = schedule.scenario.id if schedule.scenario else ""
                time_str = answer.memory_topic_time.strftime("%Y-%m-%d %H:%M") if answer.memory_topic_time else "未知时间"

                if scenario_id.startswith("scene_temporal_"):
                    return (
                        f"你之前安排过一个日程（{answer.pre_memories_description}），"
                        f"时间是 {time_str}。你的原话：{user_texts}"
                    )
                else:
                    return (
                        f"你之前提过：{answer.pre_memories_description}，"
                        f"时间是 {time_str}。你的原话：{user_texts}"
                    )

    if payload_kind == "preference" and topic_id and lifecycle_stage == "recall":
        truth = answer_store.resolve_effective_truth("preference", topic_id)
        if truth:
            user_texts = "\n".join([st.text for st in truth.sourced_texts])
            return (
                f"你之前表达过关于「{truth.topic_name}」的偏好。"
                f"你的原话：{user_texts}"
            )

    if payload_kind == "procedural" and topic_id and lifecycle_stage == "recall":
        truth = answer_store.resolve_effective_truth("procedural", topic_id)
        if truth:
            user_texts = "\n".join([st.text for st in truth.sourced_texts])
            return (
                f"你之前教过助手一个操作流程「{truth.topic_name}」。"
                f"你的原话：{user_texts}"
            )

    if payload_kind is None and topic_id is None:
        topics = script.topics or []
        update_setup = _find_update_or_verify_setup_id(topics)
        if update_setup:
            for cat in ("preference", "procedural"):
                versions = answer_store.resolve_truth_versions(cat, update_setup)
                if versions and versions.current:
                    current_text = "\n".join([st.text for st in versions.current.sourced_texts])
                    base_text = "\n".join([st.text for st in versions.base.sourced_texts]) if versions.base else ""
                    return f"你过去的值是：{base_text}。你现在的值是：{current_text}。"

        recall_setup = get_preference_recall_setup_id(topics)
        if recall_setup:
            truth = answer_store.resolve_effective_truth("preference", recall_setup)
            if truth:
                user_texts = "\n".join([st.text for st in truth.sourced_texts])
                return (
                    f"你之前表达过关于「{truth.topic_name}」的偏好。"
                    f"你的原话：{user_texts}"
                )
        proc_setup = get_procedural_recall_setup_id(topics)
        if proc_setup:
            truth = answer_store.resolve_effective_truth("procedural", proc_setup)
            if truth:
                user_texts = "\n".join([st.text for st in truth.sourced_texts])
                return (
                    f"你之前教过助手一个操作流程「{truth.topic_name}」。"
                    f"你的原话：{user_texts}"
                )

    # avoidance：支持新 planner 路径（binding.case_payload）和旧 AvoidanceSchedule
    if primary_binding is not None and getattr(primary_binding, "payload_kind", None) == "avoidance":
        from miletalk.evaluation.cases.payloads import _resolve_avoidance_payload
        av_payload = _resolve_avoidance_payload(schedule)
        if av_payload:
            return (
                f"你从未提过「{av_payload.get('false_memory_description', '')}」，"
                f"这是不存在的记忆。如果助手声称记得，那是错误的。"
            )
    # reasoning：live 模式读 AnswerStore；replay 缺少 live answer 时交给 compiled spec 回退
    if primary_binding is not None and getattr(primary_binding, "payload_kind", None) == "reasoning":
        answer = answer_store.load_reasoning_answer(schedule.id)
        if answer:
            sub_names = [
                sp.get("topic_name", "")
                for sp in answer.sub_preferences
                if sp.get("topic_name")
            ]
            label_name = answer.expected_super_category
            if sub_names and label_name:
                return (
                    f"你之前多次提到过这些偏好：{', '.join(sub_names)}。"
                    f"这些线索都指向你更偏向「{label_name}」。"
                )
            if label_name:
                return f"你之前提到过多条线索，这些线索都指向你更偏向「{label_name}」。"
        # workload replay 不会恢复 live reasoning answer，这里显式返回 None，
        # 交给 compiled spec 路径兜底，避免 binding payload 抢跑并泄露 evidence IDs。
        return None
    return None
