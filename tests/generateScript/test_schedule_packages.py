from datetime import datetime
from importlib import import_module
from pathlib import Path
import random
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    MemorySchedule,
    NavigationSchedule,
    PreferenceTopic,
    Scenario,
    Script,
    Session,
    Stage,
    SessionTestBinding,
    StandardSchedule,
    TestSessionRole,
)
from miletalk.evaluation.review.reviewer import reviewer
from miletalk.evaluation.workload_build.scheduler import ScriptScheduleFactory
from miletalk.evaluation.cases.resolver import (
    get_schedule_test_bindings_for_schedule,
    set_schedule_test_bindings,
)
from miletalk.data_catalog.registry import SCENARIOS


screenwriter_module = import_module("miletalk.evaluation.workload_build.screenwriter")

def _factory(topic_case_targets: dict | None = None) -> ScriptScheduleFactory:
    # scheduler 全程依赖全局 random，固定种子让 package 分配确定化，
    # 否则连续 create_schedule 的类型/绑定顺序会随全局随机序列漂移（flaky）。
    random.seed(20260625)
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
            "procedural_recall_explicit": 0,
            "procedural_recall_implicit": 0,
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
    assert get_schedule_test_bindings_for_schedule(queued[0])[0].role == TestSessionRole.SETUP
    assert get_schedule_test_bindings_for_schedule(queued[1])[0].role == TestSessionRole.GAP
    assert get_schedule_test_bindings_for_schedule(queued[2])[0].role == TestSessionRole.TRIGGER
    assert get_schedule_test_bindings_for_schedule(queued[2])[0].payload_kind == "schedule"
    assert get_schedule_test_bindings_for_schedule(queued[2])[0].is_primary is True


def test_navigation_schedule_registers_navigation_test_case():
    factory = _factory()
    factory.schedule_count = 10
    factory.nav_min_sessions = 0

    schedule = factory.create_navigation_schedule()

    assert len(factory.test_cases) == 1
    test_case = next(iter(factory.test_cases.values()))
    assert test_case.primary_case_type == "navigation_recall"
    assert len(get_schedule_test_bindings_for_schedule(schedule)) == 1
    binding = get_schedule_test_bindings_for_schedule(schedule)[0]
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
            "procedural_recall_explicit": 0,
            "procedural_recall_implicit": 0,
            "preference_update": 0,
            "procedural_update": 0,
        }
    )
    factory.schedule_count = 1

    for _ in range(3):
        factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert len(queued) == 3
    assert get_schedule_test_bindings_for_schedule(queued[0])[-1].payload_kind == "preference"
    assert get_schedule_test_bindings_for_schedule(queued[0])[-1].lifecycle_stage == "setup"
    assert get_schedule_test_bindings_for_schedule(queued[1])[-1].role == TestSessionRole.GAP
    assert get_schedule_test_bindings_for_schedule(queued[2])[-1].payload_kind == "preference"
    assert get_schedule_test_bindings_for_schedule(queued[2])[-1].lifecycle_stage == "recall"
    assert get_schedule_test_bindings_for_schedule(queued[2])[-1].is_primary is True


def test_create_schedule_plans_update_chain_across_sessions():
    factory = _factory(
        {
            "preference_recall": 0,
            "procedural_recall_explicit": 0,
            "procedural_recall_implicit": 0,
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
    assert any(b.lifecycle_stage == "setup" for b in get_schedule_test_bindings_for_schedule(queued[0]))
    assert any(b.lifecycle_stage == "recall" for b in get_schedule_test_bindings_for_schedule(queued[2]))
    assert any(
        b.role == TestSessionRole.TRIGGER and b.is_primary
        for b in get_schedule_test_bindings_for_schedule(queued[4])
    )
    assert any(
        b.role == TestSessionRole.TRIGGER and b.is_primary
        for b in get_schedule_test_bindings_for_schedule(queued[6])
    )


def test_topic_case_bindings_can_attach_to_memory_group():
    factory = _factory(
        {
            "preference_recall": 1,
            "procedural_recall_explicit": 0,
            "procedural_recall_implicit": 0,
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
        for binding in get_schedule_test_bindings_for_schedule(schedule)
        if binding.payload_kind == "preference"
    ]
    assert len(bindings) == 3
    assert {type(schedule).__name__ for schedule in queued} != {"StandardSchedule"}


def test_topic_case_bindings_can_attach_to_navigation_schedule():
    factory = _factory(
        {
            "preference_recall": 1,
            "procedural_recall_explicit": 0,
            "procedural_recall_implicit": 0,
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
    assert get_schedule_test_bindings_for_schedule(queued[0])[-1].lifecycle_stage == "setup"
    assert get_schedule_test_bindings_for_schedule(queued[1])[-1].role == TestSessionRole.GAP
    assert get_schedule_test_bindings_for_schedule(queued[2])[-1].lifecycle_stage == "recall"
    assert get_schedule_test_bindings_for_schedule(queued[2])[-1].is_primary is True


def test_reasoning_case_uses_reasoning_topic_catalog_for_setup_sessions():
    """_plan_reasoning_case() 从 reasoning_topic.yaml 取 evidence，不再读 preference topics。"""
    factory = _factory()
    factory.schedule_count = 10

    produced = factory._plan_reasoning_case(sub_pref_count=2)
    queued = list(factory.schedule_queue.queue)

    assert produced == 3
    sub1, sub2, trigger = queued
    # sub-pref setup sessions
    assert get_schedule_test_bindings_for_schedule(sub1)[-1].payload_kind == "preference"
    assert get_schedule_test_bindings_for_schedule(sub1)[-1].lifecycle_stage == "setup"
    assert get_schedule_test_bindings_for_schedule(sub2)[-1].payload_kind == "preference"
    # reasoning trigger session
    trigger_binding = next(
        b for b in get_schedule_test_bindings_for_schedule(trigger) if b.payload_kind == "reasoning"
    )
    assert trigger_binding.is_primary is True
    # case_payload 携带了 selected_topic_ids
    payload = trigger_binding.case_payload
    assert payload is not None
    sub1_topic = get_schedule_test_bindings_for_schedule(sub1)[-1].topic_id
    sub2_topic = get_schedule_test_bindings_for_schedule(sub2)[-1].topic_id
    assert sub1_topic.startswith("reasoning_")
    assert sub2_topic.startswith("reasoning_")
    assert sub1_topic in payload.get("selected_topic_ids", [])
    assert sub2_topic in payload.get("selected_topic_ids", [])
    assert payload.get("domain_id")
    assert payload.get("label_id")


def test_memory_schedule_recall_stage_is_normalized_to_wake_word():
    stages = [Stage(description="schedule_recall: 你询问面壁同学是否还记得你之前提过的安排")]
    scenario = Scenario(id="scene_airport_pickup", name="接人", interval=30)

    screenwriter_module._normalize_schedule_recall_stage("memory", scenario, stages)

    assert stages[0].description == "schedule_recall: You wake up Mibi"


def test_schedule_recall_stage_is_inserted_when_missing():
    # 去 LLM 后 memory 场景没有现成 schedule_recall stage，应补插
    stages = [Stage(description="You wake up Mibi and tell it you're heading to home.")]
    scenario = Scenario(id="scene_airport_pickup", name="Airport Pickup", interval=30)

    screenwriter_module._normalize_schedule_recall_stage("memory", scenario, stages)

    descs = [s.description for s in stages]
    assert any(d.startswith("schedule_recall:") for d in descs), f"未补插 schedule_recall: {descs}"


def test_temporal_conflict_schedule_recall_stage_keeps_conflict_statement():
    original = "schedule_recall: 你提到想把一个新的会面安排在2024年07月02日 17:40"
    stages = [Stage(description=original)]
    scenario = Scenario(id="scene_temporal_conflict_appointment", name="日程冲突-医疗预约", interval=30)

    screenwriter_module._normalize_schedule_recall_stage("memory", scenario, stages)

    assert stages[0].description == original


def test_temporal_conflict_schedule_recall_stage_is_inserted_when_missing():
    stages = [Stage(description="You ask Mibi to save a contact.")]
    scenario = Scenario(
        id="scene_temporal_conflict_maintenance",
        name="Schedule Conflict - Car Service",
        interval=30,
    )
    schedule = MemorySchedule(
        scenario=scenario,
        related_pre_schedule_id="pre-1",
        template_context={"appointment_time": "2024-06-21T15:30:00"},
    )

    screenwriter_module._normalize_schedule_recall_stage("memory", schedule.scenario, stages, schedule=schedule)

    assert stages[0].description.startswith("schedule_recall:")
    assert "2024-06-21 15:30" in stages[0].description


def test_build_navigation_scenario_uses_current_scenario_fields():
    schedule = NavigationSchedule(
        scenario=Scenario(
            id="scene_navigation_recall",
            name="导航回忆",
            description="你想去[用户说的地方]，回忆一下[用户说的时间]那次行程",
            interval=30,
            origin="home",
            destination="historical_poi",
            is_navigation=True,
        ),
        user_time_expression="上周三下午",
        pre_link_number=2,
        destination="浦东机场",
        correct=True,
    )

    rebuilt = screenwriter_module.screenwriter._build_navigation_scenario(schedule)

    assert rebuilt.origin == "home"
    assert rebuilt.destination == "浦东机场"
    assert "[用户说的时间]" not in (rebuilt.description or "")
    assert "[用户说的地方]" not in (rebuilt.description or "")


def test_build_navigation_scenario_replaces_english_placeholders():
    schedule = NavigationSchedule(
        scenario=Scenario(
            id="scene_navigation_recall",
            name="Navigation Recall",
            description=(
                "The user asks to go to the [place the user names] they visited "
                "[the time the user names]."
            ),
            interval=30,
            origin="home",
            destination="historical_poi",
            is_navigation=True,
        ),
        user_time_expression="three days ago",
        pre_link_number=3,
        destination="Brightway Market",
        actual_time_expression="three days ago",
        correct=True,
        is_ready=True,
    )

    rebuilt = screenwriter_module.screenwriter._build_navigation_scenario(schedule)

    assert "[place the user names]" not in (rebuilt.description or "")
    assert "[the time the user names]" not in (rebuilt.description or "")
    assert "Brightway Market" in (rebuilt.description or "")
    assert "three days ago" in (rebuilt.description or "")
    assert rebuilt.destination == "Brightway Market"


def test_build_navigation_scenario_renders_user_facing_request():
    schedule = NavigationSchedule(
        scenario=Scenario(
            id="scene_navigation_recall",
            name="Navigation Recall",
            description=(
                "The user asks to go to the [place the user names] they visited "
                "[the time the user names], and the assistant navigates there "
                "based on the navigation history."
            ),
            interval=30,
            origin="home",
            destination="historical_poi",
            is_navigation=True,
        ),
        user_time_expression="yesterday",
        pre_link_number=1,
        destination="Maple Park",
        actual_time_expression="yesterday",
        correct=True,
        is_ready=True,
        template_context={"calendar_date": "2024-06-21"},
    )

    rebuilt = screenwriter_module.screenwriter._build_navigation_scenario(schedule)

    assert rebuilt.description == (
        "Please take me to Maple Park, the place I went "
        "yesterday (last Thursday, 2024-06-20)."
    )
    assert "The user asks" not in rebuilt.description
    assert "assistant navigates" not in rebuilt.description


def test_build_navigation_scenario_avoids_double_article_for_named_place():
    schedule = NavigationSchedule(
        scenario=Scenario(
            id="scene_navigation_recall",
            name="Navigation Recall",
            description=(
                "The user asks to go to the [place the user names] they visited "
                "[the time the user names]."
            ),
            interval=30,
            origin="home",
            destination="historical_poi",
            is_navigation=True,
        ),
        user_time_expression="yesterday",
        pre_link_number=1,
        destination="The Brass Lantern Brasserie",
        actual_time_expression="yesterday",
        correct=True,
        is_ready=True,
    )

    rebuilt = screenwriter_module.screenwriter._build_navigation_scenario(schedule)

    assert "the The Brass" not in (rebuilt.description or "")
    assert "to The Brass Lantern Brasserie" in (rebuilt.description or "")


def test_navigation_assignment_is_not_serialized_into_script_topics():
    from miletalk.evaluation.workload_build.testcase_allocator import TestAssignment

    schedule = NavigationSchedule(
        scenario=Scenario(
            id="scene_navigation_recall",
            name="导航回忆",
            description="你想去[用户说的地方]，回忆一下[用户说的时间]那次行程",
            interval=30,
            origin="home",
            destination="historical_poi",
            is_navigation=True,
        ),
        user_time_expression="上周三下午",
        pre_link_number=2,
        destination="浦东机场",
        correct=True,
    )
    assignment = TestAssignment(
        topic=schedule,
        test_case_id="nav-recall-test",
        role="trigger",
        payload_kind="navigation",
        lifecycle_stage="recall",
    )

    assert screenwriter_module.screenwriter._assignment_to_dict(assignment) is None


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

    sched = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_home", name="晚高峰回家", interval=30),
    )
    set_schedule_test_bindings(
        sched.id,
        [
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
    script = Script(
        schedule=sched,
        topics=[],
        stages=[],
    )
    session = Session(id=2, started_at=datetime(2025, 1, 2, 8, 0, 0), script=script, turns=[])

    ground_truth = reviewer._resolve_ground_truth(session, answer_store)

    assert "程序性记忆答案" in ground_truth
    assert "先解锁再打开空调" in ground_truth


def test_standard_schedule_dump_does_not_include_legacy_testcase_fields():
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_home", name="晚高峰回家", interval=30),
    )

    dumped = schedule.model_dump(mode="json")

    assert "forced_preference_topic_id" not in dumped
    assert "forced_procedural_topic_id" not in dumped
    assert "procedural_trigger_mode" not in dumped
    assert "package_id" not in dumped


def test_workload_round_trip_uses_test_bindings_without_legacy_schedule_fields():
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_home", name="晚高峰回家", interval=30),
    )
    set_schedule_test_bindings(
        schedule.id,
        [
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
    script = Script(
        schedule=schedule,
        topics=[
            PreferenceTopic(
                id="pref_setup_user_nickname",
                name="称呼偏好",
                description="记录称呼偏好",
            )
        ],
        stages=[],
    )

    payload = script.model_dump(mode="json")
    dumped_schedule = payload["schedule"]

    assert "test_bindings" not in dumped_schedule
    assert get_schedule_test_bindings_for_schedule(schedule)[0].payload_kind == "preference"
    assert "forced_preference_topic_id" not in dumped_schedule
    assert "package_id" not in dumped_schedule
