# miletalk/core/preference_manager.py
"""
偏好话题管理器

负责管理偏好话题的状态（解锁/锁定），以及处理话题转换逻辑。
独立于静态数据注册表，管理运行时状态。
"""
from __future__ import annotations
from typing import List, Dict, Optional

from miletalk.core.models import PreferenceTopic, PreferenceRecallTopic, ProceduralTopic, ProceduralRecallTopic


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
    
    def revert_unlock(self, topic_id: str) -> bool:
        """回退解锁（用于 session 提前终止时，偏好实际未建立的情况）"""
        if topic_id in self._unlocked and self._unlocked[topic_id]:
            self._unlocked[topic_id] = False
            return True
        return False
    
    def reset(self) -> None:
        """重置所有话题为初始状态"""
        for topic_id, topic in self._topics.items():
            self._unlocked[topic_id] = topic.is_unlocked
        self._assigned.clear()
    
    def get_unlocked_setup_ids(self) -> List[str]:
        """获取所有已解锁且有 linked_recall_topic 的 setup 话题 ID
        
        用于偏好 recall 保底：优先选取这些话题以确保 recall 能被触发。
        排除 reasoning_group 话题（它们不走 recall 路径）。
        
        Returns:
            已解锁 setup 话题的 ID 列表
        """
        result = []
        for topic_id, is_unlocked in self._unlocked.items():
            if is_unlocked:
                topic = self._topics.get(topic_id)
                if topic and topic.linked_recall_topic and not getattr(topic, 'reasoning_group', None):
                    result.append(topic_id)
        return result
    
    def process_selected_topic(self, topic_id: str) -> Optional[PreferenceTopic | PreferenceRecallTopic]:
        """
        处理选中的偏好话题
        
        逻辑：
        - 如果话题未解锁 → 返回原话题（preference_setup）
        - 如果话题已解锁 → 返回 linked_recall_topic（preference_recall）
        
        Args:
            topic_id: 偏好话题 ID
            
        Returns:
            处理后的话题对象，如果不存在返回 None
        """
        topic = self._topics.get(topic_id)
        if topic is None:
            return None
        
        if self._unlocked.get(topic_id, False):
            # 已解锁，返回 linked_recall_topic
            if topic.linked_recall_topic:
                return topic.linked_recall_topic[0]  # 返回第一个关联话题
            return topic  # 没有关联话题则返回原话题
        else:
            # 未解锁，返回原话题
            return topic
    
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
    
    def unlock(self, topic_id: str) -> bool:
        if topic_id in self._unlocked:
            self._unlocked[topic_id] = True
            self._assigned.discard(topic_id)
            return True
        return False
    
    def revert_unlock(self, topic_id: str) -> bool:
        """回退解锁（用于 session 提前终止时，程序性记忆实际未建立的情况）"""
        if topic_id in self._unlocked and self._unlocked[topic_id]:
            self._unlocked[topic_id] = False
            return True
        return False
    
    def reset(self) -> None:
        for topic_id, topic in self._topics.items():
            self._unlocked[topic_id] = topic.is_unlocked
        self._assigned.clear()
    
    def get_unlocked_setup_ids(self) -> List[str]:
        """获取所有已解锁且有 linked_recall_topic 的 setup 话题 ID
        
        Returns:
            已解锁 setup 话题的 ID 列表
        """
        result = []
        for topic_id, is_unlocked in self._unlocked.items():
            if is_unlocked:
                topic = self._topics.get(topic_id)
                if topic and topic.linked_recall_topic:
                    result.append(topic_id)
        return result
    
    def process_selected_topic(self, topic_id: str) -> Optional[ProceduralTopic | ProceduralRecallTopic]:
        topic = self._topics.get(topic_id)
        if topic is None:
            return None
        if self._unlocked.get(topic_id, False):
            if topic.linked_recall_topic:
                return topic.linked_recall_topic[0]
            return topic
        else:
            return topic
    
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








