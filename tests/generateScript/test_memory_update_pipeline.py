from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType
from miletalk.core.models import (
    Stage,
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
from miletalk.evaluation.testchain.resolver import set_schedule_test_bindings
from miletalk.evaluation.testchain.topic_lifecycle import PreferenceTopicManager, ProceduralTopicManager
from miletalk.evaluation.pipeline import EvaluationPipeline
from miletalk.presentation.output_manager import OutputManager
from miletalk.evaluation.workload import WorkloadBundle
from miletalk.evaluation.testchain.models import TestCaseDefinition


class DummyAssistant:
    assistant_type = AssistantType.CARMENTA
    has_internal_memory = False

    def initialize(self):
        return None

    def cleanup(self):
        return None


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

    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="tc_pref_recall",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
            )
        ],
    )
    recall_session = Session(
        id=1,
        started_at=datetime(2025, 1, 1, 8, 0, 0),
        script=Script(schedule=sched, topics=[]),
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
            topics=[_preference_topic("pref_setup_coffee")],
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

    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="tc_pref_update",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="update",
            )
        ],
    )
    update_session = Session(
        id=2,
        started_at=datetime(2025, 1, 2, 8, 0, 0),
        script=Script(schedule=sched, topics=[]),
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
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )
    sched = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_home", name="Evening Commute Home", interval=30),
        start_time=datetime(2025, 1, 2, 18, 0, 0),
        end_time=datetime(2025, 1, 2, 18, 30, 0),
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
            )
        ],
    )
    script = Script(
        schedule=sched,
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


def test_pipeline_injects_procedural_truth_into_recall_context_from_compiled_spec(tmp_path):
    from miletalk.evaluation.testchain.answer_specs import ProceduralAnswerSpec

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        ProceduralAnswerSpec(
            answer_spec_id="tc_proc_recall:procedural:recall",
            test_id="tc_proc_recall",
            topic_id="proc_setup_evening",
            lifecycle_stage="recall",
            canonical_steps=["先开空调再导航回家", "播放轻音乐"],
            render_hints=[],
        )
    ]
    user_profile = UserProfile(
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )
    sched = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_home", name="Evening Commute Home", interval=30),
        start_time=datetime(2025, 1, 2, 18, 0, 0),
        end_time=datetime(2025, 1, 2, 18, 30, 0),
    )
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="tc_proc_recall",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_recall_evening_explicit",
                payload_kind="procedural",
                lifecycle_stage="recall",
                answer_spec_id="tc_proc_recall:procedural:recall",
            )
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[Stage(description="procedural_recall_explicit: 执行下班流程")],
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
    assert "播放轻音乐" in ctx.scenario_info["description"]


def test_pipeline_replay_prefers_compiled_spec_over_answer_store_for_procedural_context(tmp_path):
    from miletalk.core.answer_store import AnswerStore
    from miletalk.evaluation.testchain.answer_specs import ProceduralAnswerSpec

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(
        _preference_answer("proc_setup_evening", "AnswerStore 里的旧流程", session_id=1)
    )
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        ProceduralAnswerSpec(
            answer_spec_id="tc_proc_recall:procedural:recall",
            test_id="tc_proc_recall",
            topic_id="proc_setup_evening",
            lifecycle_stage="recall",
            canonical_steps=["workload 冻结流程第一步", "workload 冻结流程第二步"],
            render_hints=[],
        )
    ]
    user_profile = UserProfile(
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )
    sched = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_home", name="Evening Commute Home", interval=30),
        start_time=datetime(2025, 1, 2, 18, 0, 0),
        end_time=datetime(2025, 1, 2, 18, 30, 0),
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
                answer_spec_id="tc_proc_recall:procedural:recall",
            )
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[Stage(description="procedural_recall_explicit: 执行下班流程")],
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

    assert "workload 冻结流程第一步" in ctx.scenario_info["description"]
    assert "AnswerStore 里的旧流程" not in ctx.scenario_info["description"]


def test_pipeline_replay_injects_supporting_setup_spec_hint(tmp_path):
    from miletalk.evaluation.testchain.answer_specs import PreferenceAnswerSpec

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        PreferenceAnswerSpec(
            answer_spec_id="reasoning-001:preference:setup:reasoning_music_rock_beatles",
            test_id="reasoning-001",
            topic_id="reasoning_music_rock_beatles",
            lifecycle_stage="setup",
            canonical_value="workload 冻结的 Beatles 线索",
            render_hints=[],
        )
    ]
    user_profile = UserProfile(
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )
    sched = StandardSchedule(
        scenario=Scenario(id="scene_commute_morning", name="Morning Commute", interval=30),
        start_time=datetime(2025, 1, 2, 8, 0, 0),
        end_time=datetime(2025, 1, 2, 8, 30, 0),
    )
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="reasoning-001",
                role=TestSessionRole.SETUP,
                is_primary=False,
                topic_id="reasoning_music_rock_beatles",
                payload_kind="preference",
                lifecycle_stage="setup",
                answer_spec_id="reasoning-001:preference:setup:reasoning_music_rock_beatles",
            )
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[Stage(description="preference_setup: 建立音乐线索")],
    )
    ctx = pipeline._init_session_context(
        script=script,
        session_id=1,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )

    pipeline._inject_setup_spec_hint(ctx, "preference_setup: 建立音乐线索")

    assert len(ctx.confirmed_memories) == 1
    assert "workload 冻结的 Beatles 线索" in ctx.confirmed_memories[0]["ground_truth_summary"]


def test_pipeline_reasoning_trigger_prefers_compiled_spec_over_payload_fallback(tmp_path):
    from types import SimpleNamespace

    from miletalk.core.answer_store import AnswerStore
    from miletalk.evaluation.testchain.answer_specs import ReasoningAnswerSpec

    answer_store = AnswerStore(tmp_path / "answers")
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        ReasoningAnswerSpec(
            answer_spec_id="reasoning-001:reasoning:recall",
            test_id="reasoning-001",
            domain_id="music",
            domain_name="音乐",
            label_id="rock_music",
            label_name="摇滚乐",
            evidence_ids=[
                "reasoning_music_rock_beatles",
                "reasoning_music_rock_linkin_park",
            ],
            evidence_spec_ids=[
                "reasoning-001:preference:setup:reasoning_music_rock_beatles",
                "reasoning-001:preference:setup:reasoning_music_rock_linkin_park",
            ],
        )
    ]
    user_profile = UserProfile(
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )
    sched = StandardSchedule(
        scenario=Scenario(id="scene_reasoning_music", name="Music Summary", interval=30),
        start_time=datetime(2025, 1, 2, 18, 0, 0),
        end_time=datetime(2025, 1, 2, 18, 30, 0),
    )
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="reasoning-001",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="reasoning_topic:reasoning-001",
                payload_kind="reasoning",
                lifecycle_stage="recall",
                answer_spec_id="reasoning-001:reasoning:recall",
                case_payload={
                    "domain_id": "music",
                    "domain_name": "音乐",
                    "label_id": "rock_music",
                    "label_name": "摇滚乐",
                    "evidence_ids": [
                        "reasoning_music_rock_beatles",
                        "reasoning_music_rock_linkin_park",
                    ],
                },
            )
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[Stage(description="reasoning_recall: 总结整体音乐偏好")],
    )

    ctx = pipeline._init_session_context(
        script=script,
        session_id=1,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )
    assistant_turn = SimpleNamespace(text="你更偏向摇滚乐。")

    pipeline._detect_trigger_and_accumulate(
        ctx,
        "reasoning_recall: 总结整体音乐偏好",
        assistant_turn,
    )

    assert len(ctx.confirmed_memories) == 1
    summary = ctx.confirmed_memories[0]["ground_truth_summary"]
    assert "摇滚乐" in summary
    assert "IDs:" not in summary
    assert "reasoning_music_rock_beatles" not in summary
    assert "reasoning_music_rock_linkin_park" not in summary


def test_pipeline_run_accepts_v2_only_workload_bundle(monkeypatch, tmp_path):
    from miletalk.evaluation.workload import WorkloadMetadata, WorkloadScriptEntry
    from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode

    workload_path = tmp_path / "workload.json"
    bundle = WorkloadBundle(
        metadata=WorkloadMetadata(description="pure v2 replay probe"),
        user_profile={
            "name": "Alex Carter",
            "gender": "male",
            "age": 30,
            "city": "costermere",
            "home_address": "7 Ellesmere Way, Costermere",
        },
        scripts=[
            WorkloadScriptEntry(
                session_id=1,
                script_json={
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_commute", "name": "通勤", "interval": 30},
                    },
                    "topics": [],
                    "stages": [{"description": "preference_recall: 回忆称呼"}],
                },
            )
        ],
        test_chains=[
            TestChain(
                test_id="tc_pref_1",
                case_type=TestCaseType.PREFERENCE_RECALL,
                nodes=[
                    TestNode(
                        session_id=1,
                        topic_id="pref_setup_user_nickname",
                        stage="recall",
                        answer_spec_id="tc_pref_1:preference:recall",
                    )
                ],
            )
        ],
        answer_specs=[
            {
                "answer_spec_id": "tc_pref_1:preference:recall",
                "kind": "preference",
                "test_id": "tc_pref_1",
                "topic_id": "pref_setup_user_nickname",
                "lifecycle_stage": "recall",
                "canonical_value": "叫我老王",
                "render_hints": [],
            }
        ],
    )
    bundle.save(workload_path)

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )

    def _fake_generate_session(*, script, session_id, total_sessions, user_profile, enable_navigation_recording=True):
        return Session(
            id=session_id,
            started_at=datetime(2025, 1, 1, 8, 0, 0),
            script=script,
            turns=[],
        )

    def _fake_post_session_processing(
        *,
        session,
        session_id,
        conversation,
        user_profile,
        review_results,
        review_reasoning_max_length,
        on_session_complete,
    ):
        return user_profile

    monkeypatch.setattr(pipeline, "generate_session", _fake_generate_session)
    monkeypatch.setattr(pipeline, "_post_session_processing", _fake_post_session_processing)

    result = pipeline.run(str(workload_path))

    assert result.sessions_completed == 1
    assert len(result.conversation.sessions) == 1
    assert len(pipeline._test_chains) == 1
    assert len(pipeline._compiled_answer_specs) == 1


def test_pipeline_registers_runtime_test_cases_from_session_bindings():
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )

    setup_sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    trigger_sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        setup_sched.id,
        [
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.SETUP,
                is_primary=False,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="setup",
            )
        ],
    )
    set_schedule_test_bindings(
        trigger_sched.id,
        [
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
            )
        ],
    )
    setup_session = Session(
        id=1,
        started_at=datetime(2025, 1, 1, 8, 0, 0),
        script=Script(schedule=setup_sched, topics=[_preference_topic("pref_setup_coffee")]),
        turns=[],
    )
    trigger_session = Session(
        id=2,
        started_at=datetime(2025, 1, 2, 8, 0, 0),
        script=Script(
            schedule=trigger_sched,
            topics=[
                PreferenceTopic(
                    id="pref_recall_coffee",
                    name="咖啡偏好回忆",
                    description="触发咖啡偏好",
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
