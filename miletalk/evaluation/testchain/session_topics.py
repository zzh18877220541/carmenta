"""
session_topics.py

将 schedule.test_bindings 投影为 screenwriter 可直接消费的 session topic 列表。
"""
from __future__ import annotations

from typing import Any, Dict, List


def _build_old_value_summary(answer_store, category: str, topic_id: str) -> str:
    if not answer_store:
        return ""
    truth = answer_store.resolve_effective_truth(category, topic_id)
    if not truth or not truth.sourced_texts:
        return ""
    return "；".join(st.text for st in truth.sourced_texts[:2])


def _serialize_topic(topic, binding=None) -> Dict[str, Any]:
    topic_type = getattr(topic, "topic_type", "")
    if hasattr(topic_type, "value"):
        topic_type = topic_type.value
    entry: Dict[str, Any] = {
        "id": topic.id,
        "name": topic.name,
        "description": topic.description,
        "type": str(topic_type),
    }
    dependency_id = getattr(topic, "dependency_id", None)
    if dependency_id:
        entry["dependency_id"] = dependency_id
    old_value = getattr(topic, "old_value_summary", None)
    if old_value:
        entry["old_value"] = old_value
    verify_mode = getattr(topic, "verify_mode", None)
    if verify_mode:
        entry["verify_mode"] = verify_mode
    if binding is not None:
        entry["test_id"] = getattr(binding, "test_id", None)
        entry["role"] = getattr(getattr(binding, "role", None), "value", getattr(binding, "role", None))
        entry["payload_kind"] = getattr(binding, "payload_kind", None)
        entry["lifecycle_stage"] = getattr(binding, "lifecycle_stage", None)
        entry["trigger_mode"] = getattr(binding, "trigger_mode", None)
        entry["is_primary"] = bool(getattr(binding, "is_primary", False))
    return entry


def build_runtime_topics_from_bindings(schedule, answer_store=None) -> Dict[str, List[object]]:
    """仅从 test_bindings 解析 topic-level testcase 对应的 runtime topics。"""
    from miletalk.core.models import ProceduralRecallTopic
    from miletalk.evaluation.testchain.topic_lifecycle import (
        get_preference_topic_manager,
        get_procedural_topic_manager,
    )

    pref_manager = get_preference_topic_manager()
    proc_manager = get_procedural_topic_manager()
    forced_preference_topics: List[object] = []
    forced_procedural_topics: List[object] = []

    def _append_preference(topic):
        if topic is not None and all(existing.id != topic.id for existing in forced_preference_topics):
            forced_preference_topics.append(topic)

    def _append_procedural(topic):
        if topic is not None and all(existing.id != topic.id for existing in forced_procedural_topics):
            forced_procedural_topics.append(topic)

    for binding in getattr(schedule, "test_bindings", []) or []:
        if not getattr(binding, "topic_id", None):
            continue
        if not getattr(binding, "payload_kind", None):
            continue
        if not getattr(binding, "lifecycle_stage", None):
            continue

        topic_id = binding.topic_id
        if binding.payload_kind == "preference":
            old_value_summary = ""
            if binding.lifecycle_stage in ("update", "verify"):
                old_value_summary = _build_old_value_summary(
                    answer_store,
                    "preference",
                    topic_id,
                )
            _append_preference(
                pref_manager.build_topic_for_stage(
                    topic_id,
                    binding.lifecycle_stage,
                    old_value_summary=old_value_summary,
                )
            )
        elif binding.payload_kind == "procedural":
            old_value_summary = ""
            if binding.lifecycle_stage in ("update", "verify"):
                old_value_summary = _build_old_value_summary(
                    answer_store,
                    "procedural",
                    topic_id,
                )
            topic = proc_manager.build_topic_for_stage(
                topic_id,
                binding.lifecycle_stage,
                old_value_summary=old_value_summary,
            )
            if (
                topic is not None
                and getattr(binding, "trigger_mode", None) == "implicit"
                and isinstance(topic, ProceduralRecallTopic)
            ):
                topic = topic.model_copy(update={
                    "description": (
                        f"{topic.description}（隐式触发：用户不会直接提起之前教过的流程，"
                        f"只会自然进入场景。）"
                    )
                })
            _append_procedural(topic)

    return {
        "preference_topics": forced_preference_topics,
        "procedural_topics": forced_procedural_topics,
    }


def build_session_topics_from_bindings(schedule, answer_store=None) -> List[Dict[str, Any]]:
    """从 bindings 生成 screenwriter 直接消费的 session topic 列表。"""
    from miletalk.core.models import ProceduralRecallTopic
    from miletalk.evaluation.testchain.topic_lifecycle import (
        get_preference_topic_manager,
        get_procedural_topic_manager,
    )

    pref_manager = get_preference_topic_manager()
    proc_manager = get_procedural_topic_manager()
    entries: List[Dict[str, Any]] = []
    seen_ids: set[str] = set()

    for binding in getattr(schedule, "test_bindings", []) or []:
        topic_id = getattr(binding, "topic_id", None)
        lifecycle_stage = getattr(binding, "lifecycle_stage", None)
        payload_kind = getattr(binding, "payload_kind", None)
        if not topic_id or not lifecycle_stage:
            continue
        topic = None
        if payload_kind == "preference":
            old_value_summary = ""
            if lifecycle_stage in ("update", "verify"):
                old_value_summary = _build_old_value_summary(
                    answer_store,
                    "preference",
                    topic_id,
                )
            topic = pref_manager.build_topic_for_stage(
                topic_id,
                lifecycle_stage,
                old_value_summary=old_value_summary,
            )
        elif payload_kind == "procedural":
            old_value_summary = ""
            if lifecycle_stage in ("update", "verify"):
                old_value_summary = _build_old_value_summary(
                    answer_store,
                    "procedural",
                    topic_id,
                )
            topic = proc_manager.build_topic_for_stage(
                topic_id,
                lifecycle_stage,
                old_value_summary=old_value_summary,
            )
            if (
                topic is not None
                and getattr(binding, "trigger_mode", None) == "implicit"
                and isinstance(topic, ProceduralRecallTopic)
            ):
                topic = topic.model_copy(update={
                    "description": (
                        f"{topic.description}（隐式触发：用户不会直接提起之前教过的流程，"
                        f"只会自然进入场景。）"
                    )
                })
        if topic is None:
            continue
        if topic.id in seen_ids:
            continue
        entries.append(_serialize_topic(topic, binding=binding))
        seen_ids.add(topic.id)

    return entries
