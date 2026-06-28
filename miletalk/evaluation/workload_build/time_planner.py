from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from miletalk.core.models import MemorySchedule, NavigationSchedule, PreSchedule, ScriptSchedule


_SLOT_STARTS = {
    "first_session": "10:30",
    "workday_school_dropoff": "07:00",
    "workday_commute_outbound": "08:10",
    "workday_optional_day": "13:00",
    "workday_school_pickup": "16:30",
    "workday_commute_return": "18:10",
    "workday_optional_night": "20:30",
    "weekend_optional_day": "11:00",
    "weekend_optional_evening": "19:00",
}

_START_JITTER_MINUTES = 15
_INTERVAL_DELTA_MINUTES = 10
_MIN_INTERVAL_MINUTES = 10

# recall（MemorySchedule）的上车时间须早于 appointment：start = appointment - 行程 - buffer。
# 真实行程时长来自地图 route_duration；无地图时用下面的回退提前量做保守估计，
# 仍保证 start_time 严格早于 appointment（到达 ≈ 告知时间）。
_BOARDING_FALLBACK_LEAD_MINUTES = 20
# 在已知 route_duration 时，额外预留的缓冲（停车、步行、找科室等）。
_BOARDING_BUFFER_MINUTES = 10


def _build_slot_datetime(calendar_date: str, slot_tag: str) -> datetime:
    start_str = _SLOT_STARTS.get(slot_tag)
    if start_str is None:
        raise ValueError(f"未知的 benchmark slot_tag: {slot_tag}")
    return datetime.strptime(f"{calendar_date} {start_str}:00", "%Y-%m-%d %H:%M:%S")


def compute_appointment_time(
    calendar_date: str,
    slot_tag: str,
    rng: Optional[random.Random] = None,
) -> datetime:
    """计算 schedule 的统一 appointment_time（告知=发生）。

    供 scheduler 在 pre/memory 配对时调用一次，把结果写入两个 schedule 的
    template_context，保证 setup/recall 共享同一时间。base 来自 memory slot，
    再叠加 ±jitter。
    """
    base = _build_slot_datetime(calendar_date, slot_tag)
    r = rng or random
    jitter_seconds = r.randint(-_START_JITTER_MINUTES * 60, _START_JITTER_MINUTES * 60)
    return base + timedelta(seconds=jitter_seconds)


class BenchmarkTimePlanner:
    def schedule_time(self, schedule: ScriptSchedule) -> Dict[str, Optional[datetime]]:
        ctx = getattr(schedule, "template_context", None) or {}
        calendar_date = ctx.get("calendar_date")
        slot_tag = ctx.get("slot_tag")
        if not calendar_date or not slot_tag:
            raise ValueError("BenchmarkTimePlanner 需要 schedule.template_context.calendar_date/slot_tag")

        base_start = _build_slot_datetime(calendar_date, slot_tag)
        jitter_seconds = random.randint(
            -_START_JITTER_MINUTES * 60, _START_JITTER_MINUTES * 60
        )
        start_time = base_start + timedelta(seconds=jitter_seconds)

        memory_topic_time = self._memory_topic_time(schedule, start_time)

        # recall（MemorySchedule）：上车时间须早于 appointment（发生=告知）。
        # 把 start_time 锚定到 appointment - 提前量，而非独立的 slot jitter，
        # 否则上车时间可能晚于预约时间。无地图时用回退提前量。
        appointment = self._appointment_time_from_context(schedule)
        if isinstance(schedule, MemorySchedule) and appointment is not None:
            route_seconds = self._route_duration_seconds(schedule)
            if route_seconds is not None:
                lead = timedelta(seconds=route_seconds) + timedelta(
                    minutes=_BOARDING_BUFFER_MINUTES
                )
            else:
                lead = timedelta(minutes=_BOARDING_FALLBACK_LEAD_MINUTES)
            start_time = appointment - lead

        base_interval = int(schedule.scenario.interval)
        delta_seconds = random.randint(
            -_INTERVAL_DELTA_MINUTES * 60, _INTERVAL_DELTA_MINUTES * 60
        )
        actual_interval_seconds = max(
            _MIN_INTERVAL_MINUTES * 60, base_interval * 60 + delta_seconds
        )
        end_time = start_time + timedelta(seconds=actual_interval_seconds)

        # recall（MemorySchedule）：session 结束不能晚于 appointment，
        # 否则 recall 对话进行到一半预约就过了。能装下就用 interval，装不下截到 appointment。
        if isinstance(schedule, MemorySchedule) and appointment is not None:
            end_time = min(end_time, appointment)

        return {
            "start_time": start_time,
            "end_time": end_time,
            "memory_topic_time": memory_topic_time,
        }

    def _memory_topic_time(
        self,
        schedule: ScriptSchedule,
        start_time: datetime,
    ) -> Optional[datetime]:
        # 统一的 appointment_time（告知时间 = 发生时间）由 scheduler 在配对时
        # 确定并写入 pre/memory 两个 schedule 的 template_context，两侧读同一值。
        appointment = self._appointment_time_from_context(schedule)
        if appointment is not None:
            return appointment

        if isinstance(schedule, MemorySchedule):
            return start_time
        if isinstance(schedule, PreSchedule):
            ctx: Dict[str, Any] = schedule.template_context or {}
            target_date = ctx.get("memory_target_calendar_date")
            target_slot_tag = ctx.get("memory_target_slot_tag")
            if not target_date or not target_slot_tag:
                return None
            base = _build_slot_datetime(target_date, target_slot_tag)
            jitter_seconds = random.randint(
                -_START_JITTER_MINUTES * 60, _START_JITTER_MINUTES * 60
            )
            return base + timedelta(seconds=jitter_seconds)
        if isinstance(schedule, NavigationSchedule):
            return None
        return None

    @staticmethod
    def _appointment_time_from_context(schedule: ScriptSchedule) -> Optional[datetime]:
        """读取 scheduler 写入 template_context 的统一 appointment_time（ISO 字符串）。"""
        ctx = getattr(schedule, "template_context", None) or {}
        raw = ctx.get("appointment_time")
        if not raw:
            return None
        try:
            return datetime.fromisoformat(raw)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _route_duration_seconds(schedule: ScriptSchedule) -> Optional[int]:
        """读取 build 流程注入的真实行程时长（秒）；无地图时返回 None。"""
        ctx = getattr(schedule, "template_context", None) or {}
        raw = ctx.get("route_duration_seconds")
        if raw is None:
            return None
        try:
            seconds = int(raw)
        except (ValueError, TypeError):
            return None
        return seconds if seconds > 0 else None


benchmark_time_planner = BenchmarkTimePlanner()
