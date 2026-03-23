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


def _build_slot_datetime(calendar_date: str, slot_tag: str) -> datetime:
    start_str = _SLOT_STARTS.get(slot_tag)
    if start_str is None:
        raise ValueError(f"未知的 benchmark slot_tag: {slot_tag}")
    return datetime.strptime(f"{calendar_date} {start_str}:00", "%Y-%m-%d %H:%M:%S")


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

        base_interval = int(schedule.scenario.interval)
        delta_seconds = random.randint(
            -_INTERVAL_DELTA_MINUTES * 60, _INTERVAL_DELTA_MINUTES * 60
        )
        actual_interval_seconds = max(
            _MIN_INTERVAL_MINUTES * 60, base_interval * 60 + delta_seconds
        )
        end_time = start_time + timedelta(seconds=actual_interval_seconds)

        memory_topic_time = self._memory_topic_time(schedule, start_time)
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


benchmark_time_planner = BenchmarkTimePlanner()
