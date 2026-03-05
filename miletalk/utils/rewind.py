# miletalk/utils/rewind.py
"""
回溯引擎 - Bad Case 重放的核心逻辑

负责将 pipeline 状态精确回退到指定的 session/turn 位置，
包括截断对话历史、恢复记忆快照、重建 pipeline 内部状态。

用法：
    engine = RewindEngine()
    result = engine.rewind_to(
        state=checkpoint_state,
        target_session=5, target_turn=3,
        assistant=assistant,
        memory_tracker=tracker,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
        answer_store=answer_store,
    )
"""
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


@dataclass
class RewindResult:
    """回溯引擎的输出"""
    user_profile: Any
    conversation: Any
    memory_tools: Any
    navigation_tools: Any
    sessions_completed: int
    start_session_id: int
    resume_turn_id: int
    target_script: Optional[Any] = None
    success: bool = True
    message: str = ""


class RewindEngine:
    """
    回溯引擎

    支持两种回溯场景：
    1. 回溯到 session 边界：截断到已完成的 session，从下一个 session 重新开始
    2. 回溯到 session 内的某个 turn：截断该 session 到目标 turn，从该 turn 继续
    """

    def rewind_to(
        self,
        state,
        target_session: int,
        target_turn: int,
        assistant=None,
        memory_tracker=None,
        memory_tools=None,
        navigation_tools=None,
        answer_store=None,
    ) -> RewindResult:
        """
        将 pipeline 状态回退到指定位置。

        Args:
            state: PipelineState 对象（当前 checkpoint）
            target_session: 目标 session ID
            target_turn: 目标 turn ID（0 表示 session 开头）
            assistant: 助手实例（用于恢复外部记忆）
            memory_tracker: MemoryTracker 实例（用于查找记忆快照）
            memory_tools: MemoryTools 实例
            navigation_tools: NavigationTools 实例
            answer_store: AnswerStore 实例
        """
        from miletalk.core.models import (
            UserProfile, Conversation, Memory, Script,
            ScheduleType, StandardSchedule, MemorySchedule, PreSchedule,
            NavigationSchedule, AvoidanceSchedule, PreferenceReasoningSchedule,
        )
        from miletalk.utils.checkpoint import PipelineState

        # 1. 恢复 user_profile
        user_profile = None
        if state.user_profile:
            user_profile = UserProfile.model_validate(state.user_profile)

        # 2. 恢复 conversation 并截断
        conversation = Conversation(id=1, sessions=[])
        if state.conversation:
            conversation = Conversation.model_validate(state.conversation)

        conversation, truncated_session = self._truncate_conversation(
            conversation, target_session, target_turn
        )

        # 3. 恢复内部记忆状态
        if memory_tools is not None:
            self._restore_internal_memories(state, memory_tools, memory_tracker, target_session, target_turn)

        # 4. 恢复导航状态
        if navigation_tools is not None:
            self._restore_navigation(state, navigation_tools)

        # 5. 恢复答案预存
        if answer_store is not None and state.answers:
            answer_store.clear_all()
            answer_store.restore_from_dict(state.answers)

        # 6. 恢复外部助手记忆快照
        if assistant is not None and memory_tracker is not None:
            self._restore_external_memories(
                assistant, memory_tracker, target_session, target_turn
            )

        # 7. 查找目标 session 的 Script
        target_script = self._find_target_script(state, target_session)

        # 计算 sessions_completed
        sessions_completed = len(conversation.sessions)
        start_session_id = target_session
        resume_turn_id = target_turn

        msg = (
            f"回溯完成: -> Session {target_session}, Turn {target_turn} "
            f"(保留 {sessions_completed} 个完整 session)"
        )
        logger.info(f"[RewindEngine] {msg}")

        return RewindResult(
            user_profile=user_profile,
            conversation=conversation,
            memory_tools=memory_tools,
            navigation_tools=navigation_tools,
            sessions_completed=sessions_completed,
            start_session_id=start_session_id,
            resume_turn_id=resume_turn_id,
            target_script=target_script,
            success=True,
            message=msg,
        )

    # ========== 内部方法 ==========

    @staticmethod
    def _truncate_conversation(conversation, target_session: int, target_turn: int):
        """
        截断 conversation 到目标位置。

        - target_turn == 0: 只保留 session < target_session 的完整 sessions
        - target_turn > 0:  保留 session < target_session 的完整 sessions
                            + target_session 的 turns[:target_turn]
        """
        kept_sessions = []
        truncated_session = None

        for session in conversation.sessions:
            if session.id < target_session:
                kept_sessions.append(session)
            elif session.id == target_session and target_turn > 0:
                session.turns = [t for t in session.turns if t.id < target_turn]
                session.terminated_early = False
                session.termination_reason = None
                truncated_session = session
                kept_sessions.append(session)

        conversation.sessions = kept_sessions
        return conversation, truncated_session

    @staticmethod
    def _restore_internal_memories(state, memory_tools, memory_tracker, target_session, target_turn):
        """恢复内部记忆工具到目标时刻的状态"""
        from miletalk.core.models import Memory

        if memory_tracker is not None:
            nearest = memory_tracker.find_nearest_snapshot(target_session, target_turn)
            if nearest is not None:
                _, snapshot_path = nearest
                snapshot_data = memory_tracker.load_snapshot(snapshot_path)
                memory_tools.clear_all_memories()
                for mem_dict in snapshot_data:
                    memory = Memory.model_validate(mem_dict)
                    memory_tools._memories[memory.id] = memory
                memory_tools.save_memories()
                logger.info(f"[RewindEngine] 从快照恢复内部记忆: {len(snapshot_data)} 条")
                return

        memory_tools.clear_all_memories()
        for mem_dict in state.memories:
            memory = Memory.model_validate(mem_dict)
            memory_tools._memories[memory.id] = memory
        memory_tools.save_memories()

    @staticmethod
    def _restore_navigation(state, navigation_tools):
        """恢复导航记录"""
        from miletalk.core.navigationtools import NavigationRecord

        navigation_tools._records.clear()
        for nav_dict in state.navigation_records:
            record = NavigationRecord.model_validate(nav_dict)
            navigation_tools._records[record.id] = record
        navigation_tools.save_records()

    @staticmethod
    def _restore_external_memories(assistant, memory_tracker, target_session, target_turn):
        """恢复外部助手的记忆快照"""
        if not assistant.supports_memory_snapshot:
            return

        nearest = memory_tracker.find_nearest_snapshot(target_session, target_turn)
        if nearest is None:
            logger.warning("[RewindEngine] 无可用的外部记忆快照，跳过恢复")
            return

        label, snapshot_path = nearest
        snapshot_data = memory_tracker.load_snapshot(snapshot_path)
        if not snapshot_data:
            return

        ok = assistant.import_memories(memories=snapshot_data)
        if ok:
            logger.info(f"[RewindEngine] 外部助手记忆已从快照 {label} 恢复")
        else:
            logger.warning(f"[RewindEngine] 外部助手记忆恢复失败")

    @staticmethod
    def _find_target_script(state, target_session: int):
        """从 checkpoint 中查找目标 session 的 Script"""
        script_data = state.scripts.get(str(target_session))
        if script_data is None:
            logger.warning(f"[RewindEngine] 未找到 Session {target_session} 的 Script 存档")
            return None

        try:
            return _deserialize_script(script_data)
        except Exception as e:
            logger.error(f"[RewindEngine] Script 反序列化失败: {e}")
            return None


def _deserialize_script(data: Dict[str, Any]):
    """
    反序列化 Script（处理多态 Schedule 子类）。

    Script.schedule 字段声明为 ScriptSchedule 基类，
    但实际是多态子类，需要根据 schedule_type 路由。
    """
    from miletalk.core.models import (
        Script, ScheduleType,
        StandardSchedule, MemorySchedule, PreSchedule,
        NavigationSchedule, AvoidanceSchedule, PreferenceReasoningSchedule,
    )

    SCHEDULE_MAP = {
        ScheduleType.STANDARD.value: StandardSchedule,
        ScheduleType.MEMORY.value: MemorySchedule,
        ScheduleType.PRE.value: PreSchedule,
        ScheduleType.NAVIGATION.value: NavigationSchedule,
        ScheduleType.AVOIDANCE.value: AvoidanceSchedule,
        ScheduleType.PREFERENCE_REASONING.value: PreferenceReasoningSchedule,
    }

    schedule_data = data.get("schedule", {})
    schedule_type_val = schedule_data.get("schedule_type", "standard")
    schedule_cls = SCHEDULE_MAP.get(schedule_type_val, StandardSchedule)

    schedule = schedule_cls.model_validate(schedule_data)
    data_copy = dict(data)
    data_copy["schedule"] = schedule
    return Script.model_validate(data_copy)
