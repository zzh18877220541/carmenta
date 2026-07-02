"""
Topic 生命周期管理器

管理偏好/程序性话题的运行时状态（解锁、recalled、updated），
以及按 lifecycle stage 构造 runtime topic payload。

从 miletalk/core/preference_manager.py 迁移而来。
"""
from __future__ import annotations

from typing import Dict, List, Literal, Optional

from miletalk.core.models import PreferenceTopic, ProceduralTopic


class PreferenceTopicManager:
    """偏好话题生命周期管理器。"""

    def __init__(self, preference_topics: List[PreferenceTopic]):
        self._topics: Dict[str, PreferenceTopic] = {
            topic.id: topic for topic in preference_topics
        }
        self._unlocked: Dict[str, bool] = {
            topic.id: getattr(topic, "is_unlocked", False) for topic in preference_topics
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
            self._unlocked[topic_id] = getattr(topic, "is_unlocked", False)
        self._recalled.clear()
        self._updated.clear()

    def build_topic_for_stage(
        self,
        topic_id: str,
        stage: Literal["setup", "recall", "update", "verify"],
        *,
        old_value_summary: str = "",
    ) -> Optional[PreferenceTopic]:
        topic = self._topics.get(topic_id)
        if topic is None:
            return None
        if stage == "setup":
            return topic
        if stage == "recall":
            linked = getattr(topic, "linked_recall_topic", None) or []
            if linked:
                return linked[0]
            from miletalk.data_catalog.registry import PREFERENCE_CHAIN_BLUEPRINTS

            for bp in PREFERENCE_CHAIN_BLUEPRINTS:
                if bp.topic_id == topic_id and bp.recall_topic_ids:
                    rid = bp.recall_topic_ids[0]
                    return PreferenceTopic(
                        id=rid,
                        name=topic.name,
                        description=f"回忆：{topic.description}",
                        user_line=bp.recall_user_lines.get(rid),
                        category=getattr(topic, "category", None),
                        answer_kind=getattr(topic, "answer_kind", "text"),
                        expected_action=getattr(topic, "expected_action", None),
                        requires=getattr(topic, "requires", None),
                    )
            return None
        if stage == "update" and getattr(topic, "is_updatable", True):
            desc = f"【偏好更新】用户告诉助手自己对「{topic.name}」的偏好发生了变化，需要更新。"
            if old_value_summary:
                desc += f"旧偏好是：{old_value_summary}。用户需要明确告知新偏好与旧偏好不同。"
            return PreferenceTopic(
                id=f"{topic_id}_update",
                name=f"{topic.name}（更新）",
                description=desc,
                user_line=getattr(topic, "update_user_line", None),
                category=getattr(topic, "category", None),
                answer_kind=getattr(topic, "answer_kind", "text"),
                expected_action=getattr(topic, "expected_action", None),
                requires=getattr(topic, "requires", None),
            )
        if stage == "verify" and getattr(topic, "is_updatable", True):
            desc = f"【更新验证】检验助手是否已使用「{topic.name}」更新后的新值，而非旧值。"
            if old_value_summary:
                desc += f"旧值是：{old_value_summary}，助手不应再使用此旧值。"
            return PreferenceTopic(
                id=f"{topic_id}_verify",
                name=f"{topic.name}（更新验证）",
                description=desc,
                category=getattr(topic, "category", None),
                answer_kind=getattr(topic, "answer_kind", "text"),
                expected_action=getattr(topic, "expected_action", None),
                requires=getattr(topic, "requires", None),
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
            self._unlocked[topic_id] = bool(
                unlocked.get(topic_id, getattr(self._topics[topic_id], "is_unlocked", False))
            )
        self._recalled = {tid for tid in state.get("recalled", []) if tid in self._topics}
        self._updated = {tid for tid in state.get("updated", []) if tid in self._topics}


class ProceduralTopicManager:
    """程序性记忆话题生命周期管理器。"""

    def __init__(self, procedural_topics: List[ProceduralTopic]):
        self._topics: Dict[str, ProceduralTopic] = {
            topic.id: topic for topic in procedural_topics
        }
        self._unlocked: Dict[str, bool] = {
            topic.id: getattr(topic, "is_unlocked", False) for topic in procedural_topics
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
            self._unlocked[topic_id] = getattr(topic, "is_unlocked", False)
        self._recalled.clear()
        self._updated.clear()

    def build_topic_for_stage(
        self,
        topic_id: str,
        stage: Literal["setup", "recall", "implicit_recall", "update", "verify"],
        *,
        old_value_summary: str = "",
    ) -> Optional[ProceduralTopic]:
        topic = self._topics.get(topic_id)
        if topic is None:
            return None
        if stage == "setup":
            return topic
        if stage == "recall":
            # 兼容旧内存对象；YAML registry 已将 linked_recall_topic 拆入 chain blueprint。
            linked = getattr(topic, "linked_recall_topic", None) or []
            if linked:
                return linked[0]
            return self._build_recall_topic_from_blueprint(topic, index=0)
        if stage == "implicit_recall":
            # 兼容旧内存对象；新静态数据用 blueprint 的第二个 recall ID 表达 implicit。
            linked = getattr(topic, "linked_recall_topic", None) or []
            for recall_topic in linked:
                topic_type = getattr(recall_topic, "topic_type", None)
                if getattr(topic_type, "value", topic_type) == "procedural_recall_implicit":
                    return recall_topic
            if linked:
                return linked[0]
            return self._build_recall_topic_from_blueprint(topic, index=1)
        if stage == "update" and getattr(topic, "is_updatable", True):
            desc = f"【流程更新】用户告诉助手「{topic.name}」的操作流程发生了变更，需要更新。"
            if old_value_summary:
                desc += f"旧流程是：{old_value_summary}。用户需要明确告知新流程与旧流程不同。"
            return ProceduralTopic(
                id=f"{topic_id}_update",
                name=f"{topic.name}（更新）",
                description=desc,
                user_line=getattr(topic, "update_user_line", None),
            )
        if stage == "verify" and getattr(topic, "is_updatable", True):
            desc = f"【更新验证】检验助手是否已执行「{topic.name}」更新后的新流程，而非旧流程。"
            if old_value_summary:
                desc += f"旧流程是：{old_value_summary}，助手不应再执行此旧流程。"
            return ProceduralTopic(
                id=f"{topic_id}_verify",
                name=f"{topic.name}（更新验证）",
                description=desc,
            )
        return None

    @staticmethod
    def _build_recall_topic_from_blueprint(
        topic: ProceduralTopic,
        *,
        index: int,
    ) -> Optional[ProceduralTopic]:
        from miletalk.data_catalog.registry import PROCEDURAL_CHAIN_BLUEPRINTS

        for bp in PROCEDURAL_CHAIN_BLUEPRINTS:
            if bp.topic_id == topic.id and len(bp.recall_topic_ids) > index:
                rid = bp.recall_topic_ids[index]
                return ProceduralTopic(
                    id=rid,
                    name=topic.name,
                    description=f"回忆：{topic.description}",
                    user_line=bp.recall_user_lines.get(rid),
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
            self._unlocked[topic_id] = bool(
                unlocked.get(topic_id, getattr(self._topics[topic_id], "is_unlocked", False))
            )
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
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS
        _preference_topic_manager = PreferenceTopicManager(PREFERENCE_TOPICS)
    return _preference_topic_manager


def reset_preference_topic_manager() -> None:
    global _preference_topic_manager
    if _preference_topic_manager is not None:
        _preference_topic_manager.reset()


def get_procedural_topic_manager() -> ProceduralTopicManager:
    global _procedural_topic_manager
    if _procedural_topic_manager is None:
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS
        _procedural_topic_manager = ProceduralTopicManager(PROCEDURAL_TOPICS)
    return _procedural_topic_manager


def reset_procedural_topic_manager() -> None:
    global _procedural_topic_manager
    if _procedural_topic_manager is not None:
        _procedural_topic_manager.reset()
