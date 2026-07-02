"""答案预存方法 — AnswerCaptureMixin"""
from __future__ import annotations

from datetime import datetime
from typing import List, TYPE_CHECKING

from miletalk.core.answer_store import (
    SourcedText,
    ScheduleAnswer,
    PreferenceAnswer,
)
from miletalk.evaluation.runtime.helpers import _pipeline_log

if TYPE_CHECKING:
    from miletalk.evaluation.runtime.helpers import SessionContext


class AnswerCaptureMixin:
    """答案预存：保存各类 ground-truth 答案"""

    def _save_schedule_answer(self, user_texts: List[SourcedText], schedule, session_id: int):
        """保存日程答案（pre_memories 阶段用户原文）"""
        if not self.answer_store or self._workload_path:
            return
        
        memory_topic_time = getattr(schedule, 'memory_topic_time', None)
        pre_memories = getattr(schedule, 'pre_memories', [])
        
        answer = ScheduleAnswer(
            pre_schedule_id=schedule.id,
            sourced_texts=user_texts,
            pre_memories_description=", ".join([m.name for m in pre_memories]) if pre_memories else "",
            memory_topic_time=memory_topic_time or datetime.now(),
            session_id=session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_schedule_answer(answer)
        _pipeline_log(f"日程答案已保存: {path.name} ({len(user_texts)} 条用户发言)", "detail")
    
    def _save_memory_update_answer(self, ctx: SessionContext) -> None:
        """保存记忆更新答案（memory_update 阶段用户原文 + 旧值）"""
        if self._workload_path or not self.answer_store or not ctx.update_setup_id or not ctx.update_category:
            return
        if not ctx.answer_memory_update_texts:
            return

        from miletalk.core.answer_store import MemoryUpdateAnswer

        base_answer = self.answer_store.load_preference_answer(ctx.update_setup_id)
        old_sourced_texts = base_answer.sourced_texts if base_answer else []
        topic_name = base_answer.topic_name if base_answer else ctx.update_setup_id
        topic_description = base_answer.topic_description if base_answer else ""

        import uuid as _uuid
        answer = MemoryUpdateAnswer(
            update_id=str(_uuid.uuid4()),
            update_category=ctx.update_category,
            target_id=ctx.update_setup_id,
            topic_name=topic_name,
            topic_description=topic_description,
            old_sourced_texts=old_sourced_texts,
            new_sourced_texts=ctx.answer_memory_update_texts,
            action="replace",
            session_id=ctx.session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_memory_update_answer(answer)
        _pipeline_log(
            f"记忆更新答案已保存: {path.name} (target={ctx.update_setup_id}, "
            f"category={ctx.update_category}, {len(ctx.answer_memory_update_texts)} 条新值)",
            "detail",
        )

    def _save_preference_answer(self, user_texts: List[SourcedText], topic_id: str, session_id: int):
        """保存偏好答案（preference_setup 阶段用户原文）"""
        if not self.answer_store or self._workload_path:
            return
        
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS
        topic = next((t for t in PREFERENCE_TOPICS if t.id == topic_id), None)
        
        answer = PreferenceAnswer(
            topic_id=topic_id,
            sourced_texts=user_texts,
            topic_name=topic.name if topic else topic_id,
            topic_description=topic.description if topic else "",
            session_id=session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_preference_answer(answer)
        _pipeline_log(f"偏好答案已保存: {path.name} ({len(user_texts)} 条用户发言)", "detail")
