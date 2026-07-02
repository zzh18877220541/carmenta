from __future__ import annotations

import random

from miletalk.configs.pipeline import WORKLOAD_PROFILES
from miletalk.core.models import MemorySchedule, NavigationSchedule, PreSchedule, UserProfile
from miletalk.data_catalog.answer_bank import get_answer_bank
from miletalk.data_catalog.profiles import get_benchmark_profile
from miletalk.data_catalog.registry import SCENARIOS
from miletalk.evaluation.workload_build.scheduler import ScriptScheduleFactory
from miletalk.evaluation.workload_build.testcase_allocator import TestCaseAllocator
from miletalk.data_catalog.registry import PROCEDURAL_TOPICS


def _benchmark_user_profile(profile_id: str = "p001") -> UserProfile:
    benchmark_profile = get_benchmark_profile(profile_id)
    assert benchmark_profile is not None
    return UserProfile.model_validate(
        benchmark_profile.to_user_profile_dict(inject_profile_id=True)
    )


def _short_test_profile() -> dict:
    profile = WORKLOAD_PROFILES.get("short-test")
    assert profile is not None
    return profile


def _short_test_skeletons(monkeypatch):
    profile = _short_test_profile()
    user_profile = _benchmark_user_profile("p001")
    random.seed(0)
    factory = ScriptScheduleFactory(SCENARIOS)
    monkeypatch.setattr(factory, "_validate_scenario", lambda scenario: True)
    return factory.generate_all_skeletons(
        day_count=profile["DAY_COUNT"],
        memory_count=profile["MEMORY_COUNT"],
        navigation_count=profile["NAVIGATION_COUNT"],
        gap_range=profile["MEMORY_GAP_DAY_RANGE"],
        user_profile=user_profile,
        schedule_layout=profile["SCHEDULE_LAYOUT"],
        memory_gap_day_range=profile["MEMORY_GAP_DAY_RANGE"],
        workday_optional_range=profile["WORKDAY_OPTIONAL_RANGE"],
        weekend_optional_range=profile["WEEKEND_OPTIONAL_RANGE"],
        calendar_anchor_date=profile["CALENDAR_ANCHOR_DATE"],
    )


def test_short_test_profile_declares_compact_five_session_workload():
    profile = _short_test_profile()

    assert profile["DAY_COUNT"] == 5
    assert profile["SCHEDULE_LAYOUT"] == "legacy-flat"
    assert profile["MEMORY_COUNT"] == 1
    assert profile["NAVIGATION_COUNT"] == 1
    assert profile["MEMORY_GAP_DAY_RANGE"] == (1, 1)
    assert profile["PREFERENCE_COUNT"] >= 1
    assert profile["PROCEDURAL_COUNT"] >= 1
    assert profile["AVOIDANCE_COUNT"] >= 1
    assert profile["COMPACT_CASE_PACKING"] is True


def test_short_test_profile_generates_five_session_skeleton(monkeypatch):
    skeletons = _short_test_skeletons(monkeypatch)
    schedules = [schedule for _, schedule in skeletons]

    assert len(skeletons) == 5
    assert sum(isinstance(schedule, PreSchedule) for schedule in schedules) == 1
    assert sum(isinstance(schedule, MemorySchedule) for schedule in schedules) == 1
    assert sum(isinstance(schedule, NavigationSchedule) for schedule in schedules) == 1


def test_short_test_legacy_flat_skeletons_have_benchmark_time_context(monkeypatch):
    skeletons = _short_test_skeletons(monkeypatch)
    schedule_by_id = {schedule.id: schedule for _, schedule in skeletons}
    answer_bank = get_answer_bank()
    procedural_scenario_ids = {
        scenario_id
        for topic in PROCEDURAL_TOPICS
        if answer_bank.has_procedural("p001", topic.id)
        for scenario_id in (getattr(topic, "linked_scenario_ids", []) or [])
    }

    for _, schedule in skeletons:
        context = schedule.template_context or {}
        assert context["layout"] == "legacy_flat"
        assert context["calendar_date"]
        assert context["slot_tag"]

    pre_schedule = next(schedule for _, schedule in skeletons if isinstance(schedule, PreSchedule))
    memory_schedule = schedule_by_id[pre_schedule.related_memory_schedule_id]
    pre_context = pre_schedule.template_context or {}
    memory_context = memory_schedule.template_context or {}

    assert pre_context["memory_target_calendar_date"] == memory_context["calendar_date"]
    assert pre_context["memory_target_slot_tag"] == memory_context["slot_tag"]
    assert pre_context["appointment_time"] == memory_context["appointment_time"]
    assert pre_context["schedule_canonical_slots"] == memory_context["schedule_canonical_slots"]
    assert pre_context["schedule_canonical_slots"]
    assert any(
        schedule.scenario.id in procedural_scenario_ids
        for session_id, schedule in skeletons
        if session_id > 2
    )


def test_short_test_allocator_packs_core_memory_case_types(monkeypatch):
    profile = _short_test_profile()
    skeletons = _short_test_skeletons(monkeypatch)
    allocator = TestCaseAllocator(
        skeletons=skeletons,
        user_profile=_benchmark_user_profile("p001"),
        seed=42,
        preference_count=profile["PREFERENCE_COUNT"],
        procedural_count=profile["PROCEDURAL_COUNT"],
        avoidance_count=profile["AVOIDANCE_COUNT"],
        second_round_preference=profile["SECOND_ROUND_PREFERENCE"],
        second_round_procedural=profile["SECOND_ROUND_PROCEDURAL"],
        compact_case_packing=profile["COMPACT_CASE_PACKING"],
    )

    allocator.allocate()
    case_types = {chain.case_type.value for chain in allocator.test_chains}

    assert {
        "schedule_recall",
        "navigation_recall",
        "preference_recall",
        "procedural_recall_explicit",
        "procedural_recall_implicit",
        "procedural_update",
        "avoidance",
        "reasoning",
    } <= case_types


def test_short_test_allocator_places_avoidance_late_enough(monkeypatch):
    profile = _short_test_profile()
    skeletons = _short_test_skeletons(monkeypatch)
    allocator = TestCaseAllocator(
        skeletons=skeletons,
        user_profile=_benchmark_user_profile("p001"),
        seed=0,
        preference_count=profile["PREFERENCE_COUNT"],
        procedural_count=profile["PROCEDURAL_COUNT"],
        avoidance_count=profile["AVOIDANCE_COUNT"],
        second_round_preference=profile["SECOND_ROUND_PREFERENCE"],
        second_round_procedural=profile["SECOND_ROUND_PROCEDURAL"],
        compact_case_packing=profile["COMPACT_CASE_PACKING"],
    )

    allocator.allocate()
    avoidance_nodes = [
        node
        for chain in allocator.test_chains
        if chain.case_type.value == "avoidance"
        for node in chain.nodes
    ]

    assert avoidance_nodes
    assert min(node.session_id for node in avoidance_nodes) >= 4
