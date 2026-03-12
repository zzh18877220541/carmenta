from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType
from miletalk.core.models import (
    Stage,
    PreferenceRecallTopic,
    PreferenceTopic,
    UserProfile,
    Scenario,
    Script,
    Session,
    StandardSchedule,
    SessionTestBinding,
    TestSessionRole,
)
from miletalk.evaluation.scoring import populate_case_metadata
from miletalk.evaluation.testchain.topic_lifecycle import PreferenceTopicManager, ProceduralTopicManager
from miletalk.evaluation.pipeline import EvaluationPipeline
from miletalk.presentation.output_manager import OutputManager
from miletalk.evaluation.workload import WorkloadBundle
from miletalk.evaluation.testchain.models import TestCaseDefinition


class DummyAssistant:
    assistant_type = AssistantType.CARMENTA


def _sourced_text(text: str, session_id: int, turn_id: int = 1):
    from miletalk.core.answer_store import SourcedText

    return SourcedText(text=text, session_id=session_id, turn_id=turn_id, speaker="user")


def _preference_answer(topic_id: str, text: str, session_id: int):
    from miletalk.core.answer_store import PreferenceAnswer

    return PreferenceAnswer(
        topic_id=topic_id,
        sourced_texts=[_sourced_text(text, session_id=session_id)],
        topic_name="咖啡偏好",
        topic_description="记录默认咖啡偏好",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def _memory_update_answer(topic_id: str, old_text: str, new_text: str, session_id: int, category: str):
    from miletalk.core.answer_store import MemoryUpdateAnswer

    return MemoryUpdateAnswer(
        update_id=f"{topic_id}-update-{session_id}",
        update_category=category,
        target_id=topic_id,
        topic_name="流程偏好" if category == "procedural" else "咖啡偏好",
        topic_description="记录流程更新" if category == "procedural" else "记录默认咖啡偏好",
        old_sourced_texts=[_sourced_text(old_text, session_id=max(session_id - 1, 1))],
        new_sourced_texts=[_sourced_text(new_text, session_id=session_id)],
        action="replace",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 9, 0, 0),
    )


def _preference_topic(topic_id: str) -> PreferenceTopic:
    return PreferenceTopic(
        id=topic_id,
        name="咖啡偏好",
        description="建立咖啡偏好",
        linked_recall_topic=[
            PreferenceRecallTopic(
                id="pref_recall_coffee",
                name="咖啡偏好回忆",
                description="触发咖啡偏好",
                dependency_id=topic_id,
            )
        ],
    )


def test_pipeline_applies_recall_lifecycle_from_topic_ids(monkeypatch, tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    pref_manager = PreferenceTopicManager([_preference_topic("pref_setup_coffee")])
    proc_manager = ProceduralTopicManager([])

    monkeypatch.setattr(
        "miletalk.evaluation.testchain.topic_lifecycle.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.evaluation.testchain.topic_lifecycle.get_procedural_topic_manager",
        lambda: proc_manager,
    )

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )

    recall_session = Session(
        id=1,
        started_at=datetime(2025, 1, 1, 8, 0, 0),
        script=Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute", name="通勤", interval=30),
                test_bindings=[
                    SessionTestBinding(
                        test_id="tc_pref_recall",
                        role=TestSessionRole.TRIGGER,
                        is_primary=True,
                        topic_id="pref_setup_coffee",
                        payload_kind="preference",
                        lifecycle_stage="recall",
                    )
                ],
            ),
            topics=[],
        ),
        turns=[],
    )
    pipeline._apply_topic_manager_lifecycle(recall_session)

    state = pref_manager.get_runtime_state()
    assert "pref_setup_coffee" in state["recalled"]


def test_pipeline_unlocks_setup_topics_after_completed_session(monkeypatch, tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    pref_manager = PreferenceTopicManager([_preference_topic("pref_setup_coffee")])
    proc_manager = ProceduralTopicManager([])

    monkeypatch.setattr(
        "miletalk.evaluation.testchain.topic_lifecycle.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.evaluation.testchain.topic_lifecycle.get_procedural_topic_manager",
        lambda: proc_manager,
    )

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )

    setup_session = Session(
        id=1,
        started_at=datetime(2025, 1, 1, 8, 0, 0),
        script=Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute", name="通勤", interval=30),
            ),
            topics=["pref_setup_coffee"],
        ),
        turns=[],
    )
    pipeline._apply_topic_manager_lifecycle(setup_session)

    assert pref_manager.is_unlocked("pref_setup_coffee") is True


def test_pipeline_applies_update_lifecycle_from_topic_ids(monkeypatch, tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    pref_manager = PreferenceTopicManager([_preference_topic("pref_setup_coffee")])
    pref_manager.unlock("pref_setup_coffee")
    pref_manager.mark_recalled("pref_setup_coffee")
    proc_manager = ProceduralTopicManager([])

    monkeypatch.setattr(
        "miletalk.evaluation.testchain.topic_lifecycle.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.evaluation.testchain.topic_lifecycle.get_procedural_topic_manager",
        lambda: proc_manager,
    )

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )

    update_session = Session(
        id=2,
        started_at=datetime(2025, 1, 2, 8, 0, 0),
        script=Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute", name="通勤", interval=30),
                test_bindings=[
                    SessionTestBinding(
                        test_id="tc_pref_update",
                        role=TestSessionRole.TRIGGER,
                        is_primary=True,
                        topic_id="pref_setup_coffee",
                        payload_kind="preference",
                        lifecycle_stage="update",
                    )
                ],
            ),
            topics=[],
        ),
        turns=[],
    )
    pipeline._apply_topic_manager_lifecycle(update_session)

    state = pref_manager.get_runtime_state()
    assert "pref_setup_coffee" in state["updated"]


def test_pipeline_injects_updated_procedural_truth_into_recall_context(tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(_preference_answer("proc_setup_evening", "先回家再播歌", session_id=1))
    answer_store.save_memory_update_answer(
        _memory_update_answer(
            topic_id="proc_setup_evening",
            old_text="先回家再播歌",
            new_text="先开空调再导航回家",
            session_id=3,
            category="procedural",
        )
    )

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )
    user_profile = UserProfile(
        name="张伟",
        gender="男",
        city="上海",
        home_address="家",
        work_address="公司",
    )
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
            start_time=datetime(2025, 1, 2, 18, 0, 0),
            end_time=datetime(2025, 1, 2, 18, 30, 0),
            test_bindings=[
                SessionTestBinding(
                    test_id="tc_proc_recall",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_setup_evening",
                    payload_kind="procedural",
                    lifecycle_stage="recall",
                )
            ],
        ),
        topics=[],
        stages=[Stage(description="procedural: 执行下班流程")],
        origin_type="work",
    )

    ctx = pipeline._init_session_context(
        script=script,
        session_id=1,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )
    pipeline._init_answer_capture_state(ctx)

    assert "先开空调再导航回家" in ctx.scenario_info["description"]
    assert "先回家再播歌" not in ctx.scenario_info["description"]


def test_pipeline_can_limit_script_producer_lookahead():
    assert EvaluationPipeline._can_produce_next_script(
        produced_scripts=1,
        sessions_completed=0,
        max_lookahead=1,
    ) is False
    assert EvaluationPipeline._can_produce_next_script(
        produced_scripts=1,
        sessions_completed=1,
        max_lookahead=1,
    ) is True


def test_pipeline_registers_runtime_test_cases_from_session_bindings():
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )

    setup_session = Session(
        id=1,
        started_at=datetime(2025, 1, 1, 8, 0, 0),
        script=Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute", name="通勤", interval=30),
            ),
            topics=["pref_setup_coffee"],
            test_bindings=[
                SessionTestBinding(
                    test_id="pref-recall-test-1",
                    role=TestSessionRole.SETUP,
                    is_primary=False,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="setup",
                )
            ],
        ),
        turns=[],
    )
    trigger_session = Session(
        id=2,
        started_at=datetime(2025, 1, 2, 8, 0, 0),
        script=Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute", name="通勤", interval=30),
            ),
            topics=["pref_recall_coffee"],
            test_bindings=[
                SessionTestBinding(
                    test_id="pref-recall-test-1",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                )
            ],
        ),
        turns=[],
    )

    populate_case_metadata(trigger_session.script, session_id=2)
    pipeline._test_registry.register_session(setup_session)
    pipeline._test_registry.register_session(trigger_session)

    test_case = pipeline._test_registry.cases["pref-recall-test-1"]
    assert test_case.primary_case_type == "preference_recall"
    assert test_case.trigger_session_id == 2
    assert test_case.supporting_session_ids == [1]
    assert trigger_session.script.case_metadata.supporting_session_ids == [1]


def test_pipeline_export_workload_includes_test_cases(tmp_path):
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        output_manager=OutputManager(base_dir=tmp_path, mode="workload"),
        enable_console=False,
    )
    profile = UserProfile(
        name="张伟",
        gender="男",
        city="上海",
        home_address="家",
        work_address="公司",
    )
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_commute", name="通勤", interval=30),
        ),
        topics=["pref_recall_coffee"],
        stages=[Stage(description="preference: 按习惯推荐咖啡")],
        test_bindings=[
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.SETUP,
                is_primary=False,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="setup",
            ),
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
            ),
        ],
    )
    populate_case_metadata(script, session_id=1)
    pipeline._test_registry.register_script(script, 1)
    pipeline._scripts_archive["1"] = script.model_dump(mode="json", serialize_as_any=True)

    pipeline._export_workload(
        user_profile=profile,
        number_of_groups=1,
        memory_ratio=0.0,
        navigation_ratio=0.0,
        insert_range=(1, 1),
        topic_counts={},
    )

    workload = WorkloadBundle.load(pipeline.output_manager.output_dir / "workload.json")

    assert len(workload.test_cases) == 1
    assert workload.test_cases[0].test_id == "pref-recall-test-1"
    assert workload.test_cases[0].supporting_session_ids == [1]


def test_prefill_route_fills_intermediate_stages():
    """_prefill_route_for_script 在起终点都有坐标时填充中间 stage"""
    from miletalk.evaluation.pipeline import _prefill_route_for_script
    from miletalk.core.models import Location

    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="s1", name="通勤", interval=30),
        ),
        stages=[
            Stage(
                description="出发",
                location=Location(type="home", name="家", coordinates=(120.0, 30.0)),
            ),
            Stage(description="途中"),
            Stage(
                description="到达",
                location=Location(type="work", name="公司", coordinates=(120.1, 30.1)),
            ),
        ],
    )

    _prefill_route_for_script(script)

    for stg in script.stages:
        loc = stg.location
        if loc and loc.coordinates:
            assert isinstance(loc.coordinates[0], float)
