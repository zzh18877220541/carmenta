"""
Topic 生命周期管理器

管理偏好/程序性话题的运行时状态（解锁、recalled、updated），
以及按 lifecycle stage 构造 runtime topic payload。

从 miletalk/core/preference_manager.py 迁移而来。
"""
from __future__ import annotations

from typing import Dict, List, Literal, Optional

from miletalk.core.models import (
    PreferenceTopic, PreferenceRecallTopic, PreferenceUpdateTopic, PreferenceVerifyTopic,
    ProceduralTopic, ProceduralRecallTopic, ProceduralUpdateTopic, ProceduralVerifyTopic,
)


class PreferenceTopicManager:
    """偏好话题生命周期管理器。"""

    def __init__(self, preference_topics: List[PreferenceTopic]):
        self._topics: Dict[str, PreferenceTopic] = {
            topic.id: topic for topic in preference_topics
        }
        self._unlocked: Dict[str, bool] = {
            topic.id: topic.is_unlocked for topic in preference_topics
        }
        self._recalled: set[str] = set()
        self._updated: set[str] = set()

    @property
    def topics(self) -> List[PreferenceTopic]:
        return list(self._topics.values())

    def get_topic(self, topic_id: str) -> Optional[PreferenceTopic]:
        return self._topics.get(topic_id)

    def is_unlocked(self, topic_id: str) -> bool:
        return self._unlocked.get(topic_id, False)

    def unlock(self, topic_id: str) -> bool:
        if topic_id in self._unlocked:
            self._unlocked[topic_id] = True
            return True
        return False

    def mark_recalled(self, topic_id: str) -> None:
        if topic_id in self._topics:
            self._recalled.add(topic_id)

    def mark_updated(self, topic_id: str) -> None:
        if topic_id in self._topics:
            self._updated.add(topic_id)

    def reset(self) -> None:
        for topic_id, topic in self._topics.items():
            self._unlocked[topic_id] = topic.is_unlocked
        self._recalled.clear()
        self._updated.clear()

    def build_topic_for_stage(
        self,
        topic_id: str,
        stage: Literal["setup", "recall", "update", "verify"],
        *,
        old_value_summary: str = "",
    ) -> Optional[PreferenceTopic | PreferenceRecallTopic | PreferenceUpdateTopic | PreferenceVerifyTopic]:
        topic = self._topics.get(topic_id)
        if topic is None:
            return None
        if stage == "setup":
            return topic
        if stage == "recall":
            return topic.linked_recall_topic[0] if topic.linked_recall_topic else topic
        if stage == "update" and getattr(topic, "is_updatable", True):
            desc = f"【偏好更新】用户告诉助手自己对「{topic.name}」的偏好发生了变化，需要更新。"
            if old_value_summary:
                desc += f"旧偏好是：{old_value_summary}。用户需要明确告知新偏好与旧偏好不同。"
            return PreferenceUpdateTopic(
                id=f"{topic_id}_update",
                name=f"{topic.name}（更新）",
                description=desc,
                dependency_id=topic_id,
                old_value_summary=old_value_summary,
            )
        if stage == "verify" and getattr(topic, "is_updatable", True):
            desc = f"【更新验证】检验助手是否已使用「{topic.name}」更新后的新值，而非旧值。"
            if old_value_summary:
                desc += f"旧值是：{old_value_summary}，助手不应再使用此旧值。"
            return PreferenceVerifyTopic(
                id=f"{topic_id}_verify",
                name=f"{topic.name}（更新验证）",
                description=desc,
                dependency_id=topic_id,
                old_value_summary=old_value_summary,
            )
        return None

    def get_runtime_state(self) -> Dict[str, object]:
        return {
            "unlocked": dict(self._unlocked),
            "recalled": sorted(self._recalled),
            "updated": sorted(self._updated),
        }

    def restore_runtime_state(self, state: Optional[Dict[str, object]]) -> None:
        if not state:
            return
        unlocked = state.get("unlocked", {})
        for topic_id in self._topics:
            self._unlocked[topic_id] = bool(unlocked.get(topic_id, self._topics[topic_id].is_unlocked))
        self._recalled = {tid for tid in state.get("recalled", []) if tid in self._topics}
        self._updated = {tid for tid in state.get("updated", []) if tid in self._topics}


class ProceduralTopicManager:
    """程序性记忆话题生命周期管理器。"""

    def __init__(self, procedural_topics: List[ProceduralTopic]):
        self._topics: Dict[str, ProceduralTopic] = {
            topic.id: topic for topic in procedural_topics
        }
        self._unlocked: Dict[str, bool] = {
            topic.id: topic.is_unlocked for topic in procedural_topics
        }
        self._recalled: set[str] = set()
        self._updated: set[str] = set()

    @property
    def topics(self) -> List[ProceduralTopic]:
        return list(self._topics.values())

    def get_topic(self, topic_id: str) -> Optional[ProceduralTopic]:
        return self._topics.get(topic_id)

    def is_unlocked(self, topic_id: str) -> bool:
        return self._unlocked.get(topic_id, False)

    def unlock(self, topic_id: str) -> bool:
        if topic_id in self._unlocked:
            self._unlocked[topic_id] = True
            return True
        return False

    def mark_recalled(self, topic_id: str) -> None:
        if topic_id in self._topics:
            self._recalled.add(topic_id)

    def mark_updated(self, topic_id: str) -> None:
        if topic_id in self._topics:
            self._updated.add(topic_id)

    def reset(self) -> None:
        for topic_id, topic in self._topics.items():
            self._unlocked[topic_id] = topic.is_unlocked
        self._recalled.clear()
        self._updated.clear()

    def build_topic_for_stage(
        self,
        topic_id: str,
        stage: Literal["setup", "recall", "implicit_recall", "update", "verify"],
        *,
        old_value_summary: str = "",
    ) -> Optional[ProceduralTopic | ProceduralRecallTopic | ProceduralUpdateTopic | ProceduralVerifyTopic]:
        topic = self._topics.get(topic_id)
        if topic is None:
            return None
        if stage == "setup":
            return topic
        if stage == "recall":
            return topic.linked_recall_topic[0] if topic.linked_recall_topic else topic
        if stage == "implicit_recall":
            for recall_topic in topic.linked_recall_topic:
                topic_type = getattr(recall_topic, "topic_type", None)
                if getattr(topic_type, "value", topic_type) == "procedural_recall_implicit":
                    return recall_topic
            return topic.linked_recall_topic[0] if topic.linked_recall_topic else topic
        if stage == "update" and getattr(topic, "is_updatable", True):
            desc = f"【流程更新】用户告诉助手「{topic.name}」的操作流程发生了变更，需要更新。"
            if old_value_summary:
                desc += f"旧流程是：{old_value_summary}。用户需要明确告知新流程与旧流程不同。"
            return ProceduralUpdateTopic(
                id=f"{topic_id}_update",
                name=f"{topic.name}（更新）",
                description=desc,
                dependency_id=topic_id,
                old_value_summary=old_value_summary,
            )
        if stage == "verify" and getattr(topic, "is_updatable", True):
            desc = f"【更新验证】检验助手是否已执行「{topic.name}」更新后的新流程，而非旧流程。"
            if old_value_summary:
                desc += f"旧流程是：{old_value_summary}，助手不应再执行此旧流程。"
            return ProceduralVerifyTopic(
                id=f"{topic_id}_verify",
                name=f"{topic.name}（更新验证）",
                description=desc,
                dependency_id=topic_id,
                old_value_summary=old_value_summary,
            )
        return None

    def get_runtime_state(self) -> Dict[str, object]:
        return {
            "unlocked": dict(self._unlocked),
            "recalled": sorted(self._recalled),
            "updated": sorted(self._updated),
        }

    def restore_runtime_state(self, state: Optional[Dict[str, object]]) -> None:
        if not state:
            return
        unlocked = state.get("unlocked", {})
        for topic_id in self._topics:
            self._unlocked[topic_id] = bool(unlocked.get(topic_id, self._topics[topic_id].is_unlocked))
        self._recalled = {tid for tid in state.get("recalled", []) if tid in self._topics}
        self._updated = {tid for tid in state.get("updated", []) if tid in self._topics}


# ============================================================
# 全局单例（延迟初始化）
# ============================================================

_preference_topic_manager: Optional[PreferenceTopicManager] = None
_procedural_topic_manager: Optional[ProceduralTopicManager] = None


def get_preference_topic_manager() -> PreferenceTopicManager:
    global _preference_topic_manager
    if _preference_topic_manager is None:
        from miletalk.resgistry import PREFERENCE_TOPICS
        _preference_topic_manager = PreferenceTopicManager(PREFERENCE_TOPICS)
    return _preference_topic_manager


def reset_preference_topic_manager() -> None:
    global _preference_topic_manager
    if _preference_topic_manager is not None:
        _preference_topic_manager.reset()


def get_procedural_topic_manager() -> ProceduralTopicManager:
    global _procedural_topic_manager
    if _procedural_topic_manager is None:
        from miletalk.resgistry import PROCEDURAL_TOPICS
        _procedural_topic_manager = ProceduralTopicManager(PROCEDURAL_TOPICS)
    return _procedural_topic_manager


def reset_procedural_topic_manager() -> None:
    global _procedural_topic_manager
    if _procedural_topic_manager is not None:
        _procedural_topic_manager.reset()
