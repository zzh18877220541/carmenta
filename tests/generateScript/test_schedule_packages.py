from datetime import datetime
from importlib import import_module
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    MemorySchedule,
    Scenario,
    Script,
    Session,
    SessionTestBinding,
    StandardSchedule,
    TestSessionRole,
)
from miletalk.evaluation.agents.reviewer import reviewer
from miletalk.evaluation.scheduler import ScriptScheduleFactory
from miletalk.resgistry import SCENARIOS


screenwriter_module = import_module("miletalk.evaluation.agents.screenwriter")


def _factory(topic_case_targets: dict | None = None) -> ScriptScheduleFactory:
    factory = ScriptScheduleFactory(SCENARIOS)
    factory.reset(
        memory_ratio=0.0,
        navigation_ratio=0.0,
        avoidance_ratio=0.0,
        preference_reasoning_ratio=0.0,
        insert_range=(1, 1),
        total_groups=20,
        enable_guarantee=False,
        package_targets=topic_case_targets
        or {
            "preference_recall": 0,
            "procedural_recall": 0,
            "preference_update": 0,
            "procedural_update": 0,
        },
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


def _procedural_answer(topic_id: str, text: str, session_id: int):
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
        topic_name="回家流程",
        topic_description="记录用户教过的流程",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def test_memory_schedule_group_registers_schedule_recall_test_case():
    factory = _factory()

    produced = factory.create_memory_schedule_group(insert_number=1)
    queued = list(factory.schedule_queue.queue)

    assert produced == 3
    assert len(factory.test_cases) == 1
    test_case = next(iter(factory.test_cases.values()))
    assert test_case.primary_case_type == "schedule_recall"
    assert queued[0].test_bindings[0].role == TestSessionRole.SETUP
    assert queued[1].test_bindings[0].role == TestSessionRole.GAP
    assert queued[2].test_bindings[0].role == TestSessionRole.TRIGGER
    assert queued[2].test_bindings[0].payload_kind == "schedule"
    assert queued[2].test_bindings[0].is_primary is True


def test_navigation_schedule_registers_navigation_test_case():
    factory = _factory()
    factory.schedule_count = 10
    factory.nav_min_sessions = 0

    schedule = factory.create_navigation_schedule()

    assert len(factory.test_cases) == 1
    test_case = next(iter(factory.test_cases.values()))
    assert test_case.primary_case_type == "navigation_recall"
    assert len(schedule.test_bindings) == 1
    binding = schedule.test_bindings[0]
    assert binding.test_id == test_case.test_id
    assert binding.role == TestSessionRole.TRIGGER
    assert binding.is_primary is True
    assert binding.payload_kind == "navigation"
    assert binding.topic_id is None
    assert binding.lifecycle_stage is None


def test_create_schedule_plans_preference_recall_bindings_when_target_requested():
    factory = _factory(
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
    assert queued[0].test_bindings[-1].payload_kind == "preference"
    assert queued[0].test_bindings[-1].lifecycle_stage == "setup"
    assert queued[1].test_bindings[-1].role == TestSessionRole.GAP
    assert queued[2].test_bindings[-1].payload_kind == "preference"
    assert queued[2].test_bindings[-1].lifecycle_stage == "recall"
    assert queued[2].test_bindings[-1].is_primary is True


def test_create_schedule_plans_update_chain_across_sessions():
    factory = _factory(
        {
            "preference_recall": 0,
            "procedural_recall": 0,
            "preference_update": 0,
            "procedural_update": 1,
        }
    )
    factory.schedule_count = 1

    for _ in range(7):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) == 7
    assert sorted(case.primary_case_type for case in factory.test_cases.values()) == [
        "procedural_update",
        "procedural_update",
    ]
    assert any(b.lifecycle_stage == "setup" for b in queued[0].test_bindings)
    assert any(b.lifecycle_stage == "recall" for b in queued[2].test_bindings)
    assert any(b.role == TestSessionRole.TRIGGER and b.is_primary for b in queued[4].test_bindings)
    assert any(b.role == TestSessionRole.TRIGGER and b.is_primary for b in queued[6].test_bindings)


def test_topic_case_bindings_can_attach_to_memory_group():
    factory = _factory(
        {
            "preference_recall": 1,
            "procedural_recall": 0,
            "preference_update": 0,
            "procedural_update": 0,
        }
    )
    factory.memory_ratio = 1.0
    factory.schedule_count = 1

    factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) >= 3
    bindings = [
        binding
        for schedule in queued
        for binding in schedule.test_bindings
        if binding.payload_kind == "preference"
    ]
    assert len(bindings) == 3
    assert {type(schedule).__name__ for schedule in queued} != {"StandardSchedule"}


def test_topic_case_bindings_can_attach_to_navigation_schedule():
    factory = _factory(
        {
            "preference_recall": 1,
            "procedural_recall": 0,
            "preference_update": 0,
            "procedural_update": 0,
        }
    )
    factory.navigation_ratio = 1.0
    factory.nav_min_sessions = 0
    factory.schedule_count = 10

    for _ in range(3):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert all(type(schedule).__name__ == "NavigationSchedule" for schedule in queued)
    assert queued[0].test_bindings[-1].lifecycle_stage == "setup"
    assert queued[1].test_bindings[-1].role == TestSessionRole.GAP
    assert queued[2].test_bindings[-1].lifecycle_stage == "recall"
    assert queued[2].test_bindings[-1].is_primary is True


def test_screenwriter_resolves_topics_only_from_bindings():
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        test_bindings=[
            SessionTestBinding(
                test_id="tc_pref_update",
                role=TestSessionRole.SUPPORTING,
                topic_id="pref_setup_user_nickname",
                payload_kind="preference",
                lifecycle_stage="update",
            ),
            SessionTestBinding(
                test_id="tc_proc_recall",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_evening",
                payload_kind="procedural",
                lifecycle_stage="recall",
                trigger_mode="implicit",
            ),
        ],
    )

    forced = screenwriter_module._resolve_forced_package_topics(schedule)

    assert [topic.id for topic in forced["preference_topics"]] == ["pref_setup_user_nickname_update"]
    assert [topic.id for topic in forced["procedural_topics"]] == ["proc_recall_evening"]
    assert "隐式触发" in forced["procedural_topics"][0].description


def test_implicit_procedural_plan_waits_for_matching_sessions():
    factory = _factory()
    factory._plan_recall_overlay(
        topic_id="proc_setup_evening",
        category="procedural",
        trigger_mode="implicit",
        gap_count=1,
    )

    setup_schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
    )
    non_matching_schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_morning", name="早高峰上班", interval=30),
    )
    recall_schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
    )

    factory._enqueue_schedule(setup_schedule)
    factory._enqueue_schedule(non_matching_schedule)
    factory._enqueue_schedule(recall_schedule)

    assert any(
        binding.payload_kind == "procedural"
        and binding.lifecycle_stage == "setup"
        for binding in setup_schedule.test_bindings
    )
    assert not any(
        binding.payload_kind == "procedural"
        for binding in non_matching_schedule.test_bindings
    )
    assert any(
        binding.payload_kind == "procedural"
        and binding.lifecycle_stage == "recall"
        and binding.trigger_mode == "implicit"
        and binding.is_primary is True
        for binding in recall_schedule.test_bindings
    )
    assert [topic["id"] for topic in setup_schedule.session_topics] == ["proc_setup_evening"]
    assert [topic["id"] for topic in recall_schedule.session_topics] == ["proc_recall_evening"]


def test_screenwriter_prefers_prebuilt_session_topics():
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        session_topics=[
            {
                "id": "proc_recall_evening",
                "name": "程序性记忆-执行晚间流程",
                "description": "用户自然进入下班场景，助手应主动执行晚间流程。",
                "type": "procedural_recall",
                "payload_kind": "procedural",
                "lifecycle_stage": "recall",
                "trigger_mode": "implicit",
            }
        ],
        test_bindings=[
            SessionTestBinding(
                test_id="tc_pref_update",
                role=TestSessionRole.SUPPORTING,
                topic_id="pref_setup_user_nickname",
                payload_kind="preference",
                lifecycle_stage="update",
            ),
        ],
    )

    resolved = screenwriter_module._resolve_session_topics(schedule)

    assert [topic["id"] for topic in resolved] == ["proc_recall_evening"]
    assert resolved[0]["trigger_mode"] == "implicit"


def test_screenwriter_resolves_verify_payload_topics_with_late_bound_truth(tmp_path):
    from miletalk.core.answer_store import AnswerStore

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


def test_preference_reasoning_group_uses_binding_topics_for_setup_sessions():
    """测试 _plan_reasoning_case() 产出正确的 testcase 链（已迁移到新 planner）。"""
    factory = _factory()
    factory.schedule_count = 10

    produced = factory._plan_reasoning_case(sub_pref_count=2)
    queued = list(factory.schedule_queue.queue)

    assert produced == 3
    sub1, sub2, trigger = queued
    # sub-pref setup sessions
    assert sub1.test_bindings[-1].payload_kind == "preference"
    assert sub1.test_bindings[-1].lifecycle_stage == "setup"
    assert sub2.test_bindings[-1].payload_kind == "preference"
    # reasoning trigger session
    trigger_binding = next(b for b in trigger.test_bindings if b.payload_kind == "reasoning")
    assert trigger_binding.is_primary is True
    # case_payload 携带了 selected_topic_ids
    payload = trigger_binding.case_payload
    assert payload is not None
    sub1_topic = sub1.test_bindings[-1].topic_id
    sub2_topic = sub2.test_bindings[-1].topic_id
    assert sub1_topic in payload.get("selected_topic_ids", [])
    assert sub2_topic in payload.get("selected_topic_ids", [])


def test_reviewer_resolves_topic_case_ground_truth_from_primary_binding(tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(
        _procedural_answer(
            topic_id="proc_setup_evening",
            text="先解锁再打开空调，最后导航回家。",
            session_id=1,
        )
    )

    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
            test_bindings=[
                SessionTestBinding(
                    test_id="tc_proc_recall",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_setup_evening",
                    payload_kind="procedural",
                    lifecycle_stage="recall",
                ),
            ],
        ),
        topics=[],
        stages=[],
    )
    session = Session(id=2, started_at=datetime(2025, 1, 2, 8, 0, 0), script=script, turns=[])

    ground_truth = reviewer._resolve_ground_truth(session, answer_store)

    assert "程序性记忆答案" in ground_truth
    assert "先解锁再打开空调" in ground_truth


def test_standard_schedule_dump_does_not_include_legacy_testcase_fields():
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
    )

    dumped = schedule.model_dump(mode="json")

    assert "forced_preference_topic_id" not in dumped
    assert "forced_procedural_topic_id" not in dumped
    assert "procedural_trigger_mode" not in dumped
    assert "package_id" not in dumped


def test_workload_round_trip_uses_test_bindings_without_legacy_schedule_fields():
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        test_bindings=[
            SessionTestBinding(
                test_id="tc_pref_recall",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_user_nickname",
                payload_kind="preference",
                lifecycle_stage="recall",
            )
        ],
    )
    script = Script(schedule=schedule, topics=["pref_setup_user_nickname"], stages=[])

    payload = script.model_dump(mode="json")
    dumped_schedule = payload["schedule"]

    assert dumped_schedule["test_bindings"][0]["payload_kind"] == "preference"
    assert "forced_preference_topic_id" not in dumped_schedule
    assert "package_id" not in dumped_schedule
