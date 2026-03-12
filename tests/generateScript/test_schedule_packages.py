from importlib import import_module
from pathlib import Path
import sys
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import Scenario, StandardSchedule, TestSessionRole
from miletalk.evaluation.scheduler import ScriptScheduleFactory
from miletalk.resgistry import SCENARIOS


screenwriter_module = import_module("miletalk.evaluation.agents.screenwriter")


def _factory() -> ScriptScheduleFactory:
    factory = ScriptScheduleFactory(SCENARIOS)
    factory.reset(
        memory_ratio=0.0,
        navigation_ratio=0.0,
        avoidance_ratio=0.0,
        preference_reasoning_ratio=0.0,
        insert_range=(1, 1),
        total_groups=20,
        enable_guarantee=False,
    )
    return factory


def _factory_with_package_targets(package_targets: dict) -> ScriptScheduleFactory:
    factory = ScriptScheduleFactory(SCENARIOS)
    factory.reset(
        memory_ratio=0.0,
        navigation_ratio=0.0,
        avoidance_ratio=0.0,
        preference_reasoning_ratio=0.0,
        insert_range=(1, 1),
        total_groups=20,
        enable_guarantee=False,
        package_targets=package_targets,
    )
    return factory


def _preference_answer(topic_id: str, text: str, session_id: int):
    from miletalk.core.answer_store import PreferenceAnswer, SourcedText

    return PreferenceAnswer(
        topic_id=topic_id,
        sourced_texts=[
            SourcedText(
                text=text,
                session_id=session_id,
                turn_id=1,
                speaker="user",
            )
        ],
        topic_name="称呼偏好",
        topic_description="记录用户喜欢的称呼",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def test_scheduler_builds_procedural_recall_package_with_gap_and_trigger_mode():
    factory = _factory()
    assert hasattr(factory, "create_procedural_recall_package")

    produced = factory.create_procedural_recall_package(
        topic_id="proc_setup_evening",
        gap_count=2,
        trigger_mode="implicit",
    )
    queued = list(factory.schedule_queue.queue)

    assert produced == 4
    assert queued[0].forced_procedural_topic_id == "proc_setup_evening"
    assert queued[0].forced_procedural_stage == "setup"
    assert queued[1].forced_preference_topic_id is None
    assert queued[1].forced_procedural_topic_id is None
    assert queued[2].forced_preference_topic_id is None
    assert queued[2].forced_procedural_topic_id is None
    assert queued[3].forced_procedural_topic_id == "proc_setup_evening"
    assert queued[3].forced_procedural_stage == "recall"
    assert queued[3].procedural_trigger_mode == "implicit"
    assert queued[3].scenario.id == "scene_commute_evening"


def test_scheduler_registers_test_case_bindings_for_procedural_recall_package():
    factory = _factory()

    factory.create_procedural_recall_package(
        topic_id="proc_setup_evening",
        gap_count=1,
        trigger_mode="explicit",
    )
    queued = list(factory.schedule_queue.queue)

    assert len(factory.test_cases) == 1
    test_case = next(iter(factory.test_cases.values()))
    assert test_case.primary_case_type == "procedural_recall"
    assert queued[0].test_bindings[0].test_id == test_case.test_id
    assert queued[0].test_bindings[0].role == TestSessionRole.SETUP
    assert queued[1].test_bindings[0].role == TestSessionRole.GAP
    assert queued[2].test_bindings[0].role == TestSessionRole.TRIGGER
    assert queued[2].test_bindings[0].is_primary is True


def test_scheduler_builds_update_package_from_topic_metadata():
    factory = _factory()
    assert hasattr(factory, "create_update_package")

    produced = factory.create_update_package(
        topic_id="proc_setup_evening",
        category="procedural",
        gap_count=1,
    )
    queued = list(factory.schedule_queue.queue)

    assert produced == 7
    assert queued[0].forced_procedural_stage == "setup"
    assert queued[1].forced_procedural_topic_id is None
    assert queued[2].forced_procedural_stage == "recall"
    assert queued[3].forced_procedural_topic_id is None
    assert queued[4].forced_procedural_stage == "update"
    assert queued[5].forced_procedural_topic_id is None
    assert queued[6].forced_procedural_stage == "verify"
    assert queued[4].scenario.id == "scene_commute_evening"
    assert queued[6].scenario.id == "scene_commute_evening"


def test_scheduler_registers_update_and_verify_test_cases_for_update_package():
    factory = _factory()

    factory.create_update_package(
        topic_id="proc_setup_evening",
        category="procedural",
        gap_count=1,
    )
    queued = list(factory.schedule_queue.queue)

    assert len(factory.test_cases) == 2
    case_types = sorted(case.primary_case_type for case in factory.test_cases.values())
    assert case_types == ["procedural_update", "procedural_update"]
    setup_roles = sorted(binding.role.value for binding in queued[0].test_bindings)
    assert setup_roles == ["setup", "setup"]
    assert sum(binding.is_primary for binding in queued[4].test_bindings) == 1
    assert queued[4].test_bindings[0].role in {TestSessionRole.TRIGGER, TestSessionRole.SUPPORTING}
    assert sum(binding.is_primary for binding in queued[6].test_bindings) == 1
    assert any(binding.role == TestSessionRole.TRIGGER for binding in queued[6].test_bindings)


def test_memory_schedule_group_registers_schedule_recall_test_case():
    factory = _factory()

    produced = factory.create_memory_schedule_group(insert_number=1)
    queued = list(factory.schedule_queue.queue)

    assert produced == 3
    assert len(factory.test_cases) == 1
    test_case = next(iter(factory.test_cases.values()))
    assert test_case.primary_case_type == "schedule_recall"
    assert queued[0].test_bindings[0].test_id == test_case.test_id
    assert queued[0].test_bindings[0].role == TestSessionRole.SETUP
    assert queued[1].test_bindings[0].role == TestSessionRole.GAP
    assert queued[2].test_bindings[0].role == TestSessionRole.TRIGGER
    assert queued[2].test_bindings[0].is_primary is True


def test_screenwriter_resolves_forced_package_topics():
    assert hasattr(screenwriter_module, "_resolve_forced_package_topics")

    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        forced_preference_topic_id="pref_setup_user_nickname",
        forced_preference_stage="update",
        forced_procedural_topic_id="proc_setup_evening",
        forced_procedural_stage="recall",
        procedural_trigger_mode="implicit",
    )

    forced = screenwriter_module._resolve_forced_package_topics(schedule)

    assert [topic.id for topic in forced["preference_topics"]] == ["pref_setup_user_nickname_update"]
    assert [topic.id for topic in forced["procedural_topics"]] == ["proc_recall_evening"]
    assert "隐式触发" in forced["procedural_topics"][0].description


def test_screenwriter_resolves_payload_topics_from_memory_schedule_bindings():
    from miletalk.core.models import MemorySchedule, SessionTestBinding, TestSessionRole

    schedule = MemorySchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        related_pre_schedule_id="pre_1",
        test_bindings=[
            SessionTestBinding(
                test_id="tc_pref_setup",
                role=TestSessionRole.SETUP,
                is_primary=False,
                topic_id="pref_setup_user_nickname",
                payload_kind="preference",
                lifecycle_stage="setup",
            ),
            SessionTestBinding(
                test_id="tc_proc_recall",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_evening",
                payload_kind="procedural",
                lifecycle_stage="recall",
            ),
        ],
    )

    forced = screenwriter_module._resolve_forced_package_topics(schedule)

    assert [topic.id for topic in forced["preference_topics"]] == ["pref_setup_user_nickname"]
    assert [topic.id for topic in forced["procedural_topics"]] == ["proc_recall_evening"]


def test_screenwriter_resolves_verify_payload_topics_from_binding_with_late_bound_truth(tmp_path):
    from miletalk.core.answer_store import AnswerStore
    from miletalk.core.models import SessionTestBinding, TestSessionRole

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(
        _preference_answer(
            topic_id="pref_setup_user_nickname",
            text="以后叫我阿周",
            session_id=1,
        )
    )

    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        test_bindings=[
            SessionTestBinding(
                test_id="tc_pref_verify",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_user_nickname",
                payload_kind="preference",
                lifecycle_stage="verify",
            ),
        ],
    )

    forced = screenwriter_module._resolve_forced_package_topics(schedule, answer_store=answer_store)

    assert [topic.id for topic in forced["preference_topics"]] == ["pref_setup_user_nickname_verify"]
    assert forced["preference_topics"][0].old_value_summary == "以后叫我阿周"


def test_create_schedule_plans_preference_recall_overlay_when_target_requested():
    factory = _factory_with_package_targets(
        {
            "preference_recall": 1,
            "procedural_recall": 0,
            "preference_update": 0,
            "procedural_update": 0,
        }
    )
    factory.schedule_count = 1

    for _ in range(3):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) == 3
    setup_binding = queued[0].test_bindings[-1]
    assert setup_binding.payload_kind == "preference"
    assert setup_binding.lifecycle_stage == "setup"
    trigger_binding = queued[2].test_bindings[-1]
    assert trigger_binding.payload_kind == "preference"
    assert trigger_binding.lifecycle_stage == "recall"
    assert trigger_binding.is_primary is True


def test_create_schedule_plans_multiple_procedural_recall_overlays_until_target_met():
    factory = _factory_with_package_targets(
        {
            "preference_recall": 0,
            "procedural_recall": 2,
            "preference_update": 0,
            "procedural_update": 0,
        }
    )
    factory.schedule_count = 1

    for _ in range(6):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    setup_topics = [
        b.topic_id
        for s in queued
        for b in s.test_bindings
        if b.payload_kind == "procedural" and b.lifecycle_stage == "setup"
    ]
    assert len(setup_topics) == 2
    assert setup_topics[0] != setup_topics[1]


def test_screenwriter_resolves_forced_update_topics_with_late_bound_truth(tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(
        _preference_answer(
            topic_id="pref_setup_user_nickname",
            text="以后叫我阿周",
            session_id=1,
        )
    )
    original_answer_store = screenwriter_module.scheduler.script_schedule_factory.answer_store
    screenwriter_module.scheduler.script_schedule_factory.answer_store = answer_store

    try:
        schedule = StandardSchedule(
            scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
            forced_preference_topic_id="pref_setup_user_nickname",
            forced_preference_stage="update",
        )

        forced = screenwriter_module._resolve_forced_package_topics(schedule)

        assert forced["preference_topics"][0].old_value_summary == "以后叫我阿周"
    finally:
        screenwriter_module.scheduler.script_schedule_factory.answer_store = original_answer_store


def test_preference_reasoning_group_uses_forced_preference_topics():
    factory = _factory()

    produced = factory.create_preference_reasoning_group(sub_pref_count=2)
    queued = list(factory.schedule_queue.queue)
    standard_steps = queued[:-1]
    reasoning_trigger = queued[-1]

    assert produced == 3
    assert all(schedule.forced_preference_topic_id for schedule in standard_steps)
    assert all(schedule.forced_preference_stage == "setup" for schedule in standard_steps)
    assert reasoning_trigger.sub_preference_ids == [
        schedule.forced_preference_topic_id for schedule in standard_steps
    ]


def test_create_schedule_overlays_procedural_recall_onto_standard():
    factory = _factory()
    factory.schedule_count = 1

    for _ in range(3):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) == 3
    setup_binding = queued[0].test_bindings[-1]
    assert setup_binding.payload_kind == "procedural"
    assert setup_binding.lifecycle_stage == "setup"
    gap_binding = queued[1].test_bindings[-1]
    assert gap_binding.role == TestSessionRole.GAP
    trigger_binding = queued[2].test_bindings[-1]
    assert trigger_binding.payload_kind == "procedural"
    assert trigger_binding.lifecycle_stage == "recall"
    assert trigger_binding.is_primary is True


def test_create_schedule_overlays_update_package_across_sessions():
    factory = _factory()
    factory.schedule_count = 1
    factory._package_counts["procedural_recall"] = 1

    for _ in range(7):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) == 7
    setup_bindings = queued[0].test_bindings
    assert any(b.lifecycle_stage == "setup" for b in setup_bindings)
    trigger_bindings = queued[4].test_bindings
    assert any(b.role == TestSessionRole.TRIGGER and b.is_primary for b in trigger_bindings)
    verify_bindings = queued[6].test_bindings
    assert any(b.role == TestSessionRole.TRIGGER and b.is_primary for b in verify_bindings)


def test_overlay_distributes_across_memory_group():
    """package overlay 能叠加到 memory group 内的各个 schedule 上"""
    from miletalk.core.models import MemorySchedule, PreSchedule

    factory = _factory_with_package_targets(
        {"preference_recall": 1, "procedural_recall": 0, "preference_update": 0, "procedural_update": 0}
    )
    factory.memory_ratio = 1.0
    factory.schedule_count = 1

    factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) >= 3

    overlay_bindings = [
        b
        for s in queued
        for b in s.test_bindings
        if b.payload_kind == "preference"
    ]
    assert len(overlay_bindings) == 3
    roles = [b.role for b in overlay_bindings]
    assert TestSessionRole.SETUP in roles
    assert TestSessionRole.GAP in roles or TestSessionRole.TRIGGER in roles

    sched_types = {type(s).__name__ for s in queued}
    assert sched_types != {"StandardSchedule"}, (
        "memory group 的 schedule 不应全是 StandardSchedule"
    )


def test_overlay_trigger_mode_propagates_to_binding():
    """procedural implicit trigger_mode 能通过 overlay binding 传递"""
    factory = _factory()
    factory.schedule_count = 1

    for _ in range(3):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    trigger_binding = queued[-1].test_bindings[-1]
    assert trigger_binding.lifecycle_stage == "recall"
    assert trigger_binding.trigger_mode in ("explicit", "implicit")
