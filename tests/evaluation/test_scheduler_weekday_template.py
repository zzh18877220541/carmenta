from __future__ import annotations

import random
import sys
from types import SimpleNamespace
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import MemorySchedule, NavigationSchedule, PreSchedule
from miletalk.evaluation.workload_build.scheduler import ScriptScheduleFactory
from miletalk.registry import SCENARIOS


def _factory(monkeypatch, user_profile=None) -> ScriptScheduleFactory:
    factory = ScriptScheduleFactory(SCENARIOS)
    monkeypatch.setattr(factory, "_validate_scenario", lambda scenario: True)
    factory.reset(user_profile=user_profile)
    return factory


def test_weekday_template_memory_gap_uses_day_difference(monkeypatch):
    random.seed(0)
    profile = SimpleNamespace(child_name="小米", child_age=8, child_school_type="小学")
    factory = _factory(monkeypatch, user_profile=profile)

    skeletons = factory.generate_all_skeletons(
        day_count=10,
        memory_count=2,
        navigation_count=1,
        gap_range=(0, 0),
        user_profile=profile,
        schedule_layout="weekday-template",
        memory_gap_day_range=(2, 2),
        workday_optional_range=(2, 2),
        weekend_optional_range=(2, 2),
        calendar_anchor_date="2024-06-17",
    )

    schedule_by_id = {schedule.id: schedule for _, schedule in skeletons}
    pre_schedules = [schedule for _, schedule in skeletons if isinstance(schedule, PreSchedule)]
    memory_schedules = [schedule for _, schedule in skeletons if isinstance(schedule, MemorySchedule)]

    assert len(pre_schedules) == 2
    assert len(memory_schedules) == 2
    assert all((schedule.template_context or {}).get("layout") == "weekday_template" for _, schedule in skeletons)

    for pre_schedule in pre_schedules:
        memory_schedule = schedule_by_id[pre_schedule.related_memory_schedule_id]
        pre_ctx = pre_schedule.template_context or {}
        memory_ctx = memory_schedule.template_context or {}

        assert pre_schedule.gap_days == 2
        assert memory_ctx["day_index"] - pre_ctx["day_index"] == 2
        assert pre_ctx["memory_target_day_index"] == memory_ctx["day_index"]
        assert pre_ctx["memory_target_slot_tag"] == memory_ctx["slot_tag"]


def test_weekday_template_benchmark_profile_uses_schedule_override(monkeypatch):
    random.seed(3)
    profile = SimpleNamespace(
        metadata={"benchmark_profile_id": "p001"},
        city="bramleigh",
    )
    factory = _factory(monkeypatch, user_profile=profile)

    skeletons = factory.generate_all_skeletons(
        day_count=10,
        memory_count=1,
        navigation_count=0,
        gap_range=(0, 0),
        user_profile=profile,
        schedule_layout="weekday-template",
        memory_gap_day_range=(2, 2),
        workday_optional_range=(2, 2),
        weekend_optional_range=(2, 2),
        calendar_anchor_date="2024-06-17",
    )

    schedule_by_id = {schedule.id: schedule for _, schedule in skeletons}
    pre_schedule = next(schedule for _, schedule in skeletons if isinstance(schedule, PreSchedule))
    memory_schedule = schedule_by_id[pre_schedule.related_memory_schedule_id]
    topic_id = pre_schedule.pre_memories[0].id

    from miletalk.evaluation.benchmark.answer_bank import get_answer_bank

    override = get_answer_bank().lookup_schedule_override("p001", topic_id)
    assert override is not None
    assert pre_schedule.template_context["schedule_canonical_slots"] == override.canonical_slots
    assert memory_schedule.template_context["schedule_canonical_slots"] == override.canonical_slots


def test_weekday_template_navigation_respects_min_days_before(monkeypatch):
    random.seed(1)
    factory = _factory(monkeypatch, user_profile=None)

    skeletons = factory.generate_all_skeletons(
        day_count=10,
        memory_count=0,
        navigation_count=2,
        gap_range=(0, 0),
        user_profile=None,
        schedule_layout="weekday_template",
        memory_gap_day_range=(0, 0),
        workday_optional_range=(2, 2),
        weekend_optional_range=(2, 2),
        calendar_anchor_date="2024-06-17",
    )

    navigation_schedules = [schedule for _, schedule in skeletons if isinstance(schedule, NavigationSchedule)]

    assert len(navigation_schedules) == 2
    allowed_slot_tags = {
        "workday_commute_return",
        "workday_optional_night",
        "weekend_optional_day",
        "weekend_optional_evening",
    }
    for schedule in navigation_schedules:
        ctx = schedule.template_context or {}
        assert ctx["day_index"] > schedule.scenario.min_days_before
        assert ctx["slot_tag"] in allowed_slot_tags


def test_weekday_template_omits_school_slots_without_children(monkeypatch):
    random.seed(2)
    factory = _factory(monkeypatch, user_profile=None)

    skeletons = factory.generate_all_skeletons(
        day_count=6,
        memory_count=0,
        navigation_count=0,
        gap_range=(0, 0),
        user_profile=None,
        schedule_layout="weekday_template",
        memory_gap_day_range=(0, 0),
        workday_optional_range=(1, 1),
        weekend_optional_range=(1, 1),
        calendar_anchor_date="2024-06-17",
    )

    slot_tags = [
        (schedule.template_context or {}).get("slot_tag")
        for _, schedule in skeletons
        if getattr(schedule, "template_context", None)
    ]

    assert "workday_school_dropoff" not in slot_tags
    assert "workday_school_pickup" not in slot_tags
