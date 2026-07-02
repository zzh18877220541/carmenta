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
    ScheduleTopic,
    UserProfile,
)
from miletalk.evaluation.workload_build.testcase_allocator import (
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


def _benchmark_user_profile(profile_id: str = "p001") -> UserProfile:
    return UserProfile(
        name="Test User",
        gender="male",
        home_address="12 Garrowby Boulevard, Bramleigh",
        metadata={"benchmark_profile_id": profile_id},
    )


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
                ScheduleTopic(id="park_outing_plan", name="outing", description="test")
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
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS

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

    def test_compact_procedural_explicit_recall_leaves_room_for_update(self):
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS

        skeletons = _make_skeletons(
            "scene_new_car_pickup",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
            "scene_weekend_outing_park",
            "scene_commute_to_home",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            user_profile=_benchmark_user_profile("p001"),
            seed=42,
            preference_count=0,
            procedural_count=1,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
            compact_case_packing=True,
        )
        allocator._all_procedurals = [
            t for t in PROCEDURAL_TOPICS if t.id == "proc_setup_road_trip"
        ]

        allocator.allocate()
        chain = next(c for c in allocator._chains if c.topic_id == "proc_setup_road_trip")

        assert chain.recall_session is not None
        assert chain.implicit_recall_session is not None
        assert chain.recall_session < 5
        assert chain.update_session == 5


class TestPreferenceRecallAllocation:
    def test_benchmark_profile_allocates_only_answer_backed_preferences(self):
        from miletalk.data_catalog.answer_bank import get_answer_bank

        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
            "scene_commute_to_home",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            user_profile=_benchmark_user_profile("p008"),
            seed=42,
            preference_count=-1,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator._select_and_build_chains()

        bank = get_answer_bank()
        selected_pref_ids = [
            chain.topic_id
            for chain in allocator._chains
            if chain.category == "preference"
        ]

        assert selected_pref_ids
        # 契约：只分配 answer pack 里有 backing 的 preference。
        assert all(bank.has_preference("p008", topic_id) for topic_id in selected_pref_ids)
        # 反向校验：任何对 p008 没有 backing 的 preference 都不该被分配。
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS
        unbacked_ids = [
            t.id for t in PREFERENCE_TOPICS if not bank.has_preference("p008", t.id)
        ]
        assert unbacked_ids, "expected at least one unbacked preference for a meaningful check"
        assert not (set(unbacked_ids) & set(selected_pref_ids))

    def test_benchmark_profile_skips_update_without_replacement(self):
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS

        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
            "scene_commute_to_home",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            user_profile=_benchmark_user_profile("p008"),
            seed=42,
            preference_count=1,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator._all_preferences = [
            topic for topic in PREFERENCE_TOPICS
            if topic.id == "pref_setup_user_nickname"
        ]
        allocator._select_and_build_chains()
        chain = allocator._chains[0]
        chain.setup_session = 1
        chain.recall_session = 2

        allocator._allocate_chain_updates()

        assert chain.update_session is None
        assert not any(
            assignment.lifecycle_stage == "update"
            for slot in allocator._slots
            for assignment in slot.assignments
        )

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
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS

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


class TestReasoningAllocation:
    def test_reasoning_without_future_recall_does_not_leave_partial_chain(self):
        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_parking_mall",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            user_profile=_benchmark_user_profile("p001"),
            seed=42,
            preference_count=0,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator._allocate_reasoning()
        allocator._rebuild_test_chains()

        all_assignments = [a for slot in allocator._slots for a in slot.assignments]
        reasoning_assignments = [a for a in all_assignments if str(a.test_case_id).startswith("reasoning-")]
        assert reasoning_assignments == []
        assert not any(tc.primary_case_type == "reasoning" for tc in allocator.test_cases)
        assert not any(chain.case_type.value == "reasoning" for chain in allocator.test_chains)

    def test_reasoning_payload_uses_domain_label_evidence_model(self):
        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
            "scene_new_car_pickup",
            "scene_commute_to_home",
            "scene_parking_mall",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            user_profile=_benchmark_user_profile("p008"),
            seed=7,
            preference_count=0,
            procedural_count=0,
            avoidance_count=0,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator._allocate_reasoning()
        allocator._rebuild_test_chains()

        all_assignments = [a for slot in allocator._slots for a in slot.assignments]
        trigger_assignments = [
            a for a in all_assignments
            if a.payload_kind == "reasoning" and a.lifecycle_stage == "recall"
        ]
        setup_assignments = [
            a for a in all_assignments
            if str(a.test_case_id).startswith("reasoning-")
            and a.payload_kind == "preference"
            and a.lifecycle_stage == "setup"
        ]

        assert trigger_assignments
        assert setup_assignments
        assert all(a.case_payload.get("domain_id") for a in trigger_assignments)
        assert all(a.case_payload.get("label_id") for a in trigger_assignments)
        assert all(len(a.case_payload.get("evidence_ids", [])) >= 2 for a in trigger_assignments)
        assert all(a.case_payload.get("reasoning_evidence_value") for a in setup_assignments)
        assert all(getattr(a.topic, "user_line", "").startswith("You tell Mibi:") for a in setup_assignments)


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

    def test_avoidance_assignment_materializes_test_chain(self):
        skeletons = _make_skeletons(
            "scene_commute_to_work",
            "scene_parking_mall",
            "scene_scenic_drive_leisure",
            "scene_commute_to_home",
            "scene_grocery_trip",
            "scene_pharmacy_urgent",
        )
        allocator = TestCaseAllocator(
            skeletons=skeletons,
            seed=42,
            preference_count=0,
            procedural_count=0,
            avoidance_count=1,
            second_round_preference=0,
            second_round_procedural=0,
        )
        allocator.allocate()

        chains = [chain for chain in allocator.test_chains if chain.case_type.value == "avoidance"]

        assert len(chains) == 1
        assert len(chains[0].nodes) == 1
        assert chains[0].nodes[0].topic_id.startswith("avoidance_topic:")
        assert chains[0].nodes[0].stage == "recall"

        from miletalk.data_catalog.avoidance import get_false_memories

        bindings = allocator.build_test_bindings_for_session(chains[0].nodes[0].session_id)
        avoidance_binding = next(binding for binding in bindings if binding.payload_kind == "avoidance")
        payload = avoidance_binding.case_payload or {}
        false_memories = {entry.id: entry for entry in get_false_memories()}

        assert payload["false_memory_id"] in false_memories
        source = false_memories[payload["false_memory_id"]]
        assert payload["false_memory_description"] == source.description
        assert payload["false_memory_category"] == source.category
        assert payload["expected_behavior"] == source.expected_behavior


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
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS
        mapping = _build_scenario_to_procedural_map(PROCEDURAL_TOPICS)
        assert "scene_commute_to_home" in mapping
        assert "scene_commute_to_work" in mapping
        entries = mapping["scene_commute_to_home"]
        assert len(entries) >= 1
        assert entries[0]["setup_topic"].id == "proc_setup_evening"
