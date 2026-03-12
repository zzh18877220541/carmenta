# miletalk/core/preference_manager.py
"""
偏好话题管理器

负责管理偏好话题的状态（解锁/锁定），以及处理话题转换逻辑。
独立于静态数据注册表，管理运行时状态。
"""
from __future__ import annotations
from typing import List, Dict, Optional, Literal

from miletalk.core.models import (
    PreferenceTopic, PreferenceRecallTopic, PreferenceUpdateTopic, PreferenceVerifyTopic,
    ProceduralTopic, ProceduralRecallTopic, ProceduralUpdateTopic, ProceduralVerifyTopic,
)


class PreferenceTopicManager:
    """
    偏好话题管理器
    
    负责管理偏好话题的状态（解锁/锁定），以及处理话题转换逻辑：
    - 首次选择 preference_setup 话题 → 使用该话题，执行后解锁
    - 再次选择已解锁的 preference_setup 话题 → 替换为 linked_recall_topic
    """
    
    def __init__(self, preference_topics: List[PreferenceTopic]):
        """初始化偏好话题管理器
        
        Args:
            preference_topics: 偏好话题列表
        """
        # 按 ID 索引偏好话题
        self._topics: Dict[str, PreferenceTopic] = {
            topic.id: topic for topic in preference_topics
        }
        # 解锁状态（运行时状态，不持久化）
        self._unlocked: Dict[str, bool] = {
            topic.id: topic.is_unlocked for topic in preference_topics
        }
        self._assigned: set[str] = set()
        self._recalled: set[str] = set()
        self._updated: set[str] = set()
    
    @property
    def topics(self) -> List[PreferenceTopic]:
        """获取所有偏好话题"""
        return list(self._topics.values())
    
    def get_topic(self, topic_id: str) -> Optional[PreferenceTopic]:
        """根据 ID 获取偏好话题"""
        return self._topics.get(topic_id)
    
    def is_unlocked(self, topic_id: str) -> bool:
        """检查话题是否已解锁"""
        return self._unlocked.get(topic_id, False)
    
    def is_assigned(self, topic_id: str) -> bool:
        """检查话题是否已被分配到某个脚本（但对话尚未完成）"""
        return topic_id in self._assigned
    
    def mark_assigned(self, topic_id: str) -> None:
        """标记话题已被分配到脚本，防止 Producer 线程重复选择"""
        self._assigned.add(topic_id)

    def clear_assigned(self, topic_id: str) -> None:
        """清除已分配标记，允许后续重新选择"""
        self._assigned.discard(topic_id)

    def mark_recalled(self, topic_id: str) -> None:
        """标记话题已经完成 recall，可进入 update 候选池"""
        if topic_id in self._topics:
            self._recalled.add(topic_id)

    def mark_updated(self, topic_id: str) -> None:
        """标记话题已经完成 update，不再继续作为 update 候选"""
        if topic_id in self._topics:
            self._updated.add(topic_id)
            self.clear_assigned(topic_id)
    
    def unlock(self, topic_id: str) -> bool:
        """
        解锁指定话题
        
        Returns:
            是否成功解锁（如果话题不存在返回 False）
        """
        if topic_id in self._unlocked:
            self._unlocked[topic_id] = True
            self._assigned.discard(topic_id)
            return True
        return False
    
    def reset(self) -> None:
        """重置所有话题为初始状态"""
        for topic_id, topic in self._topics.items():
            self._unlocked[topic_id] = topic.is_unlocked
        self._assigned.clear()
        self._recalled.clear()
        self._updated.clear()

    def get_updatable_topics(self) -> List[PreferenceTopic]:
        """获取已经 recall 但尚未 update 的 setup 话题"""
        result = []
        for topic_id in self._recalled:
            if topic_id in self._updated:
                continue
            topic = self._topics.get(topic_id)
            if topic is None:
                continue
            if getattr(topic, "is_updatable", True):
                result.append(topic)
        return result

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
        """导出可序列化的运行态，用于 checkpoint / rewind。"""
        return {
            "unlocked": dict(self._unlocked),
            "assigned": sorted(self._assigned),
            "recalled": sorted(self._recalled),
            "updated": sorted(self._updated),
        }

    def restore_runtime_state(self, state: Optional[Dict[str, object]]) -> None:
        """从 checkpoint / rewind 恢复运行态。"""
        if not state:
            return

        unlocked = state.get("unlocked", {})
        for topic_id in self._topics:
            self._unlocked[topic_id] = bool(unlocked.get(topic_id, self._topics[topic_id].is_unlocked))

        self._assigned = {topic_id for topic_id in state.get("assigned", []) if topic_id in self._topics}
        self._recalled = {topic_id for topic_id in state.get("recalled", []) if topic_id in self._topics}
        self._updated = {topic_id for topic_id in state.get("updated", []) if topic_id in self._topics}
    
    def process_script_topics(self, topic_ids: List[str]) -> None:
        """
        处理脚本中使用的话题，解锁对应的偏好话题
        
        Args:
            topic_ids: 脚本中使用的话题 ID 列表
        """
        for topic_id in topic_ids:
            if topic_id in self._unlocked and not self._unlocked[topic_id]:
                # 如果是偏好建立话题且未解锁，则解锁
                self.unlock(topic_id)
                print(f"🔓 [偏好管理] 已解锁偏好话题: {self._topics[topic_id].name}")


# 延迟初始化的全局实例
_preference_topic_manager: Optional[PreferenceTopicManager] = None


def get_preference_topic_manager() -> PreferenceTopicManager:
    """获取全局偏好话题管理器实例（延迟初始化）"""
    global _preference_topic_manager
    if _preference_topic_manager is None:
        # 延迟导入避免循环依赖
        from miletalk.resgistry import PREFERENCE_TOPICS
        _preference_topic_manager = PreferenceTopicManager(PREFERENCE_TOPICS)
    return _preference_topic_manager


def reset_preference_topic_manager() -> None:
    """重置全局偏好话题管理器"""
    global _preference_topic_manager
    if _preference_topic_manager is not None:
        _preference_topic_manager.reset()


def create_preference_topic_manager(preference_topics: List[PreferenceTopic]) -> PreferenceTopicManager:
    """创建新的偏好话题管理器实例（不影响全局实例）"""
    return PreferenceTopicManager(preference_topics)


class ProceduralTopicManager:
    """
    程序性记忆话题管理器
    
    与 PreferenceTopicManager 完全同构的解锁机制：
    - 首次选择 procedural_setup → 使用该话题，执行后解锁
    - 再次选择已解锁的 procedural_setup → 替换为 linked_recall_topic
    """
    
    def __init__(self, procedural_topics: List[ProceduralTopic]):
        self._topics: Dict[str, ProceduralTopic] = {
            topic.id: topic for topic in procedural_topics
        }
        self._unlocked: Dict[str, bool] = {
            topic.id: topic.is_unlocked for topic in procedural_topics
        }
        self._assigned: set[str] = set()
        self._recalled: set[str] = set()
        self._updated: set[str] = set()
    
    @property
    def topics(self) -> List[ProceduralTopic]:
        return list(self._topics.values())
    
    def get_topic(self, topic_id: str) -> Optional[ProceduralTopic]:
        """根据 ID 获取程序性话题"""
        return self._topics.get(topic_id)
    
    def is_unlocked(self, topic_id: str) -> bool:
        return self._unlocked.get(topic_id, False)
    
    def is_assigned(self, topic_id: str) -> bool:
        """检查话题是否已被分配到某个脚本（但对话尚未完成）"""
        return topic_id in self._assigned
    
    def mark_assigned(self, topic_id: str) -> None:
        """标记话题已被分配到脚本，防止 Producer 线程重复选择"""
        self._assigned.add(topic_id)

    def clear_assigned(self, topic_id: str) -> None:
        """清除已分配标记，允许后续重新选择"""
        self._assigned.discard(topic_id)

    def mark_recalled(self, topic_id: str) -> None:
        """标记话题已经完成 recall，可进入 update 候选池"""
        if topic_id in self._topics:
            self._recalled.add(topic_id)

    def mark_updated(self, topic_id: str) -> None:
        """标记话题已经完成 update，不再继续作为 update 候选"""
        if topic_id in self._topics:
            self._updated.add(topic_id)
            self.clear_assigned(topic_id)
    
    def unlock(self, topic_id: str) -> bool:
        if topic_id in self._unlocked:
            self._unlocked[topic_id] = True
            self._assigned.discard(topic_id)
            return True
        return False
    
    def reset(self) -> None:
        for topic_id, topic in self._topics.items():
            self._unlocked[topic_id] = topic.is_unlocked
        self._assigned.clear()
        self._recalled.clear()
        self._updated.clear()

    def get_updatable_topics(self) -> List[ProceduralTopic]:
        """获取已经 recall 但尚未 update 的 setup 话题"""
        result = []
        for topic_id in self._recalled:
            if topic_id in self._updated:
                continue
            topic = self._topics.get(topic_id)
            if topic is None:
                continue
            if getattr(topic, "is_updatable", True):
                result.append(topic)
        return result

    def build_topic_for_stage(
        self,
        topic_id: str,
        stage: Literal["setup", "recall", "update", "verify"],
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
        """导出可序列化的运行态，用于 checkpoint / rewind。"""
        return {
            "unlocked": dict(self._unlocked),
            "assigned": sorted(self._assigned),
            "recalled": sorted(self._recalled),
            "updated": sorted(self._updated),
        }

    def restore_runtime_state(self, state: Optional[Dict[str, object]]) -> None:
        """从 checkpoint / rewind 恢复运行态。"""
        if not state:
            return

        unlocked = state.get("unlocked", {})
        for topic_id in self._topics:
            self._unlocked[topic_id] = bool(unlocked.get(topic_id, self._topics[topic_id].is_unlocked))

        self._assigned = {topic_id for topic_id in state.get("assigned", []) if topic_id in self._topics}
        self._recalled = {topic_id for topic_id in state.get("recalled", []) if topic_id in self._topics}
        self._updated = {topic_id for topic_id in state.get("updated", []) if topic_id in self._topics}
    
    def process_script_topics(self, topic_ids: List[str]) -> None:
        for topic_id in topic_ids:
            if topic_id in self._unlocked and not self._unlocked[topic_id]:
                self.unlock(topic_id)
                print(f"🔓 [程序性记忆] 已解锁: {self._topics[topic_id].name}")


_procedural_topic_manager: Optional[ProceduralTopicManager] = None


def get_procedural_topic_manager() -> ProceduralTopicManager:
    """获取全局程序性记忆话题管理器实例（延迟初始化）"""
    global _procedural_topic_manager
    if _procedural_topic_manager is None:
        from miletalk.resgistry import PROCEDURAL_TOPICS
        _procedural_topic_manager = ProceduralTopicManager(PROCEDURAL_TOPICS)
    return _procedural_topic_manager


def reset_procedural_topic_manager() -> None:
    global _procedural_topic_manager
    if _procedural_topic_manager is not None:
        _procedural_topic_manager.reset()








