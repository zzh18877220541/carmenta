"""
TestCaseAllocator unit tests -- verifies the three-stage Stage 2 allocation logic.
"""
from __future__ import annotations

import pytest

from miletalk.core.models import (
    Scenario,
    StandardSchedule,
    PreSchedule,
    MemorySchedule,
    NavigationSchedule,
    MemoryTopic,
)
from miletalk.evaluation.testcase_allocator import (
    TestCaseAllocator,
    TestAssignment,
)


def _scenario(scene_id: str, name: str = "test") -> Scenario:
    return Scenario(id=scene_id, name=name, interval=30)


def _standard(scene_id: str, name: str = "test") -> StandardSchedule:
    return StandardSchedule(scenario=_scenario(scene_id, name))


def _make_skeletons(*scene_ids: str) -> list:
    return [
        (i + 1, _standard(sid, f"scene-{sid}"))
        for i, sid in enumerate(scene_ids)
    ]


class TestAllocatorBasic:
    def test_empty_skeletons(self):
        allocator = TestCaseAllocator(skeletons=[], seed=42)
        result = allocator.allocate()
        assert result == {}
        assert allocator.test_cases == []
        assert allocator.test_chains == []

    def test_standard_sessions_get_no_native_cases(self):
        skeletons = _make_skeletons("scene_scenic_drive_leisure", "scene_parking_mall")
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        result = allocator.allocate()
        for sid in (1, 2):
            assert result.get(sid, []) == []


class TestScheduleRecallAllocation:
    def test_pre_and_memory_get_schedule_case(self):
        mem_sched = MemorySchedule(
            scenario=_scenario("scene_weekend_outing_park"),
            related_pre_schedule_id="placeholder",
        )
        pre_sched = PreSchedule(
            scenario=_scenario("scene_commute_to_work"),
            pre_memories=[
                MemoryTopic(id="park_outing_plan", name="outing", description="test")
            ],
            related_memory_schedule_id=mem_sched.id,
            insert_number=0,
        )
        mem_sched.related_pre_schedule_id = pre_sched.id

        skeletons = [(1, pre_sched), (2, mem_sched)]
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        result = allocator.allocate()

        pre_assignments = result.get(1, [])
        schedule_setups = [a for a in pre_assignments if a.payload_kind == "schedule" and a.lifecycle_stage == "setup"]
        assert len(schedule_setups) == 1

        tcs = allocator.test_cases
        schedule_cases = [tc for tc in tcs if tc.primary_case_type == "schedule_recall"]
        assert len(schedule_cases) == 1
        assert schedule_cases[0].trigger_session_id == 2

        chains = [chain for chain in allocator.test_chains if chain.case_type.value == "schedule_recall"]
        assert len(chains) == 1
        assert [node.stage for node in chains[0].nodes] == ["setup", "recall"]
        assert [node.session_id for node in chains[0].nodes] == [1, 2]


class TestProceduralImplicitAllocation:
    def test_first_match_gets_setup_second_gets_trigger(self):
        skeletons = _make_skeletons(
            "scene_commute_to_home",
            "scene_scenic_drive_leisure",
            "scene_commute_to_home",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=1,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        result = allocator.allocate()

        all_assignments = [a for assigns in result.values() for a in assigns]
        setup_topics = [
            a for a in all_assignments if a.lifecycle_stage == "setup" and a.payload_kind == "procedural"
        ]
        assert len(setup_topics) >= 1

    def test_procedural_update_waits_for_both_explicit_and_implicit_recalls(self):
        from miletalk.registry import PROCEDURAL_TOPICS

        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_scenic_drive_leisure",
            "scene_parking_mall",
            "scene_commute_to_work",
            "scene_new_car_pickup",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=1,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator._all_procedurals = [t for t in PROCEDURAL_TOPICS if t.id == "proc_setup_morning"]
        allocator._select_and_build_chains()
        chain = next(c for c in allocator._chains if c.topic_id == "proc_setup_morning")
        chain.setup_session = 1
        allocator._allocate_chain_recalls()
        allocator._allocate_procedural_implicit()
        allocator._allocate_chain_updates()

        result = {slot.session_id: slot.assignments for slot in allocator._slots}

        assert chain.recall_session is not None
        assert chain.implicit_recall_session is not None
        assert chain.update_session is not None
        assert chain.update_session > max(chain.recall_session, chain.implicit_recall_session)

        implicit_assignment = next(
            a
            for assigns in result.values()
            for a in assigns
            if a.payload_kind == "procedural" and a.trigger_mode == "implicit"
        )
        assert getattr(implicit_assignment.topic, "id", "") == "proc_recall_morning_implicit"


class TestPreferenceRecallAllocation:
    def test_preference_recall_uses_two_sessions(self):
        skeletons = _make_skeletons(
            "scene_new_car_pickup",
            "scene_commute_to_work",
            "scene_scenic_drive_leisure",
            "scene_parking_mall",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=1,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        result = allocator.allocate()

        all_assignments = [a for assigns in result.values() for a in assigns]
        pref_setups = [a for a in all_assignments if a.payload_kind == "preference" and a.lifecycle_stage == "setup"]
        pref_recalls = [a for a in all_assignments if a.payload_kind == "preference" and a.lifecycle_stage == "recall"]

        assert len(pref_setups) >= 1
        assert len(pref_recalls) >= 1

        tcs = allocator.test_cases
        pref_cases = [tc for tc in tcs if tc.primary_case_type == "preference_recall"]
        assert len(pref_cases) >= 1

        chains = [chain for chain in allocator.test_chains if chain.case_type.value == "preference_recall"]
        assert len(chains) >= 1
        assert any(any(node.stage == "setup" for node in chain.nodes) for chain in chains)
        assert any(any(node.stage == "recall" for node in chain.nodes) for chain in chains)

    def test_procedural_post_update_recalls_keep_explicit_trigger_mode(self):
        from miletalk.registry import PROCEDURAL_TOPICS

        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_scenic_drive_leisure",
            "scene_parking_mall",
            "scene_new_car_pickup",
            "scene_commute_to_work",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=1,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator._all_procedurals = [t for t in PROCEDURAL_TOPICS if t.id == "proc_setup_morning"]
        allocator._select_and_build_chains()
        chain = next(c for c in allocator._chains if c.topic_id == "proc_setup_morning")
        chain.setup_session = 1
        allocator._allocate_chain_recalls()
        allocator._allocate_procedural_implicit()
        allocator._allocate_chain_updates()
        allocator._allocate_post_update_recalls()

        result = {slot.session_id: slot.assignments for slot in allocator._slots}

        post_update_recalls = [
            a
            for assignments in result.values()
            for a in assignments
            if a.payload_kind == "procedural"
            and a.lifecycle_stage == "recall"
            and str(a.test_case_id).endswith(":post_update_recall")
        ]

        assert post_update_recalls, "应至少产出一个程序性 post-update recall"
        assert all(a.trigger_mode == "explicit" for a in post_update_recalls)


class TestBindingBridge:
    def test_build_test_bindings(self):
        skeletons = _make_skeletons(
            "scene_commute_to_home",
            "scene_commute_to_home",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator.allocate()

        bindings_1 = allocator.build_test_bindings_for_session(1)
        bindings_2 = allocator.build_test_bindings_for_session(2)

        all_bindings = bindings_1 + bindings_2
        for b in all_bindings:
            assert b.test_id
            assert b.role


class TestChainMaterialization:
    def test_navigation_recall_chain_contains_topicized_trigger(self):
        skeletons = [
            (
                1,
                NavigationSchedule(
                    scenario=_scenario("scene_navigation_recall"),
                    user_time_expression="前天",
                    pre_link_number=2,
                    correct=False,
                    destination="浦东机场",
                    actual_time_expression="上周五",
                    actual_date=None,
                    is_ready=True,
                ),
            )
        ]
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator.allocate()

        chains = allocator.test_chains
        assert len(chains) == 1
        assert chains[0].case_type.value == "navigation_recall"
        assert len(chains[0].nodes) == 1
        assert chains[0].nodes[0].topic_id.startswith("nav_topic:")
        assert chains[0].nodes[0].stage == "recall"


def _build_scenario_to_procedural_map(topics):
    """由 ProceduralTopic.linked_scenario_ids 构建场景 → 流程话题映射（测试辅助）。"""
    from collections import defaultdict

    m = defaultdict(list)
    for t in topics:
        for sid in getattr(t, "linked_scenario_ids", []) or []:
            m[sid].append({"setup_topic": t})
    return dict(m)


class TestScenarioToProceduralMap:
    def test_mapping_from_registry(self):
        from miletalk.registry import PROCEDURAL_TOPICS
        mapping = _build_scenario_to_procedural_map(PROCEDURAL_TOPICS)
        assert "scene_commute_to_home" in mapping
        assert "scene_commute_to_work" in mapping
        entries = mapping["scene_commute_to_home"]
        assert len(entries) >= 1
        assert entries[0]["setup_topic"].id == "proc_setup_evening"
