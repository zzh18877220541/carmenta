"""数据类和独立辅助函数"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

from miletalk.core.models import Conversation, UserProfile, Session, Script, Turn
from miletalk.core.answer_store import SourcedText

logger = logging.getLogger(__name__)


# =================================================
# = 类型定义
# =================================================

@dataclass
class PipelineResult:
    """Pipeline 执行结果"""
    conversation: Conversation
    user_profile: UserProfile
    sessions_completed: int
    was_interrupted: bool = False


@dataclass
class SessionContext:
    """generate_session 内部的共享上下文，替代局部变量群"""
    session: Session
    script: Script
    schedule: Any  # ScriptSchedule 的各种子类
    user_profile: UserProfile
    session_id: int
    total_sessions: int
    scenario_info: dict
    schedule_type: str
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    origin_location: Optional[Tuple[float, float]]
    origin_type: str
    origin_name: str
    pre_memories: list
    enable_navigation_recording: bool
    # 对话循环状态
    turn_id: int = 1
    stage_start_turn_index: int = 0
    prev_user_turn: Optional[Turn] = None
    prev_assistant_turn: Optional[Turn] = None
    # 答案预存状态
    answer_pre_memories_texts: List[SourcedText] = field(default_factory=list)
    answer_preference_texts: List[SourcedText] = field(default_factory=list)
    answer_procedural_texts: List[SourcedText] = field(default_factory=list)
    answer_memory_update_texts: List[SourcedText] = field(default_factory=list)
    in_pre_memories: bool = False
    in_preference_setup: bool = False
    in_procedural_setup: bool = False
    in_memory_update: bool = False
    setup_topic_id: Optional[str] = None
    procedural_setup_topic_id: Optional[str] = None
    update_setup_id: Optional[str] = None
    update_category: Optional[str] = None
    # 用户记忆反馈
    confirmed_memories: List[Dict[str, Any]] = field(default_factory=list)
    scenario_id_for_trigger: str = ""


# =================================================
# = 辅助函数
# =================================================

def _prefill_route_for_script(script) -> None:
    """在 workload 阶段为脚本预填充驾驶路线途径点。

    需要起点和终点都有坐标才能规划路线。
    """
    from miletalk.core.amap_client import is_amap_available, build_stage_locations_from_route

    if not script.stages or len(script.stages) < 2:
        return
    origin_loc = script.stages[0].location
    dest_loc = script.stages[-1].location
    if not origin_loc or not getattr(origin_loc, "coordinates", None):
        return
    if not dest_loc or not getattr(dest_loc, "coordinates", None):
        return

    if not is_amap_available():
        return

    try:
        from miletalk.core.amap_client import get_amap_client
        client = get_amap_client()
        origin_str = f"{origin_loc.coordinates[0]},{origin_loc.coordinates[1]}"
        dest_str = f"{dest_loc.coordinates[0]},{dest_loc.coordinates[1]}"

        route = client.plan_driving_route(origin=origin_str, destination=dest_str)
        if not route:
            return

        route.destination_name = dest_loc.name
        route.destination_address = dest_loc.address

        locations = build_stage_locations_from_route(
            origin_location=origin_loc.coordinates,
            origin_name=origin_loc.name or "起点",
            origin_type=origin_loc.type or "home",
            route=route,
            stage_count=len(script.stages),
        )

        for i, location in enumerate(locations):
            if i < len(script.stages):
                script.stages[i].location = location
    except Exception as e:
        logger.warning(f"workload 途径点预填充失败: {e}")


def _extract_canonical_nav_fact(script, session_id: int):
    """从已物化脚本提取一条 canonical navigation fact（NavigationRecord 对象）。

    规则：
    - 只有 script.resolved_destination 不为空才提取。
    - 排除固定锚点（家/公司等），避免被 navigation recall 误查。
    - timestamp 使用 schedule.start_time。

    Returns:
        NavigationRecord 对象，或 None（不满足条件时）。
    """
    from miletalk.core.models import NavigationRecord
    from miletalk.config import FIXED_DESTINATIONS

    resolved = getattr(script, "resolved_destination", None)
    if resolved is None:
        return None

    destination = getattr(resolved, "name", None)
    if not destination:
        return None

    if destination in FIXED_DESTINATIONS:
        return None

    schedule = script.schedule
    timestamp = getattr(schedule, "start_time", None)
    if timestamp is None:
        return None

    scenario_id = schedule.scenario.id if schedule.scenario else ""
    schedule_type = (
        schedule.schedule_type.value
        if hasattr(schedule.schedule_type, "value")
        else str(schedule.schedule_type)
    )

    return NavigationRecord(
        destination=destination,
        timestamp=timestamp,
        metadata={
            "session_id": session_id,
            "scenario_id": scenario_id,
            "schedule_type": schedule_type,
            "source": "canonical",
        },
    )


def _pipeline_log(message: str, level: str = "info", enable_console: bool = True):
    """统一的日志输出"""
    if not enable_console:
        return
    
    timestamp = datetime.now().strftime("%H:%M:%S")
    prefix_map = {
        "info": "ℹ️ ",
        "success": "✅",
        "warning": "⚠️ ",
        "error": "❌",
        "detail": "   ",
    }
    prefix = prefix_map.get(level, "")
    print(f"{prefix} [{timestamp}] {message}" if prefix else f"[{timestamp}] {message}")


def _get_topic_manager_checkpoint_state() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    from miletalk.evaluation.testchain.topic_lifecycle import (
        get_preference_topic_manager,
        get_procedural_topic_manager,
    )

    return (
        get_preference_topic_manager().get_runtime_state(),
        get_procedural_topic_manager().get_runtime_state(),
    )


def _serialize_checkpoint_conversation(conversation) -> Dict[str, Any]:
    if conversation is None:
        return {}
    return conversation.model_dump(mode="json")
