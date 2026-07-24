from datetime import datetime
import json
from pathlib import Path
from types import SimpleNamespace
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType
from miletalk.assistants.interface import AssistantResponse
from miletalk.core.models import (
    Stage,
    Location,
    PreferenceTopic,
    UserProfile,
    Scenario,
    Script,
    Session,
    StandardSchedule,
    SessionTestBinding,
    TestSessionRole,
    Turn,
)
from miletalk.evaluation.review.scoring import populate_case_metadata
from miletalk.evaluation.cases.resolver import (
    clear_schedule_test_bindings_registry,
    set_schedule_test_bindings,
)
from miletalk.evaluation.cases.topic_lifecycle import PreferenceTopicManager, ProceduralTopicManager
from miletalk.evaluation.runtime import EvaluationPipeline
from miletalk.presentation.output_manager import OutputManager
from miletalk.evaluation.workload import WorkloadBundle
from miletalk.evaluation.cases.models import TestCaseDefinition


class DummyAssistant:
    assistant_type = AssistantType.CARMENTA
    has_internal_memory = False

    def initialize(self):
        return None

    def cleanup(self):
        return None


class LifecycleRecordingAssistant(DummyAssistant):
    assistant_type = "generic_api:test"

    def __init__(self):
        self.started = []
        self.ended = []

    def start_session(self, session_id=None, current_time=None):
        self.started.append((session_id, current_time))
        return True

    def end_session(self, current_time=None):
        self.ended.append(current_time)
        return True


class ResetFailingAssistant(DummyAssistant):
    assistant_type = "generic_api:reset-fail"

    def reset_user_data(self, target="all"):
        return False


class MetadataAssistant(DummyAssistant):
    def respond(self, user_input, context, callbacks=None, formatter=None):
        return AssistantResponse(
            text="ok",
            metadata={"memory_backend": "rag", "retrieval_status": "empty_index"},
        )


class OracleMarkerAssistant(DummyAssistant):
    assistant_type = "oracle"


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


def test_pipeline_injects_current_case_truth_for_oracle_only(tmp_path):
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec

    spec = PreferenceAnswerSpec(
        answer_spec_id="tc_pref_recall:preference:recall",
        test_id="tc_pref_recall",
        topic_id="pref_setup_coffee",
        lifecycle_stage="recall",
        canonical_value="I always want an oat milk latte before the school run.",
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
                test_id="tc_pref_recall",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
                answer_spec_id="tc_pref_recall:preference:recall",
            )
        ],
    )
    script = Script(
        schedule=sched,
        topics=[_preference_topic("pref_setup_coffee")],
        stages=[Stage(description="preference_recall: recommend the coffee stop")],
    )
    session = Session(id=1, started_at=datetime(2025, 1, 2, 8, 0, 0))
    user_profile = UserProfile(
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )

    oracle_pipeline = EvaluationPipeline(
        assistant=OracleMarkerAssistant(),
        enable_console=False,
    )
    oracle_pipeline._compiled_answer_specs = [spec]
    oracle_context = oracle_pipeline._build_assistant_context(
        script=script,
        session=session,
        memories=[],
        recalled_memories=[],
        user_profile=user_profile,
        current_stage="preference_recall: recommend the coffee stop",
        stage_index=0,
    )

    assert oracle_context.metadata["oracle_mode"] == "current_case_truth"
    assert "oat milk latte" in oracle_context.metadata["oracle_ground_truth"]
    assert oracle_context.metadata["oracle_answer_spec_ids"] == ["tc_pref_recall:preference:recall"]

    normal_pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    normal_pipeline._compiled_answer_specs = [spec]
    normal_context = normal_pipeline._build_assistant_context(
        script=script,
        session=session,
        memories=[],
        recalled_memories=[],
        user_profile=user_profile,
        current_stage="preference_recall: recommend the coffee stop",
        stage_index=0,
    )

    assert "oracle_ground_truth" not in normal_context.metadata


def test_pipeline_applies_recall_lifecycle_from_topic_ids(monkeypatch, tmp_path):
    from miletalk.core.answer_store import AnswerStore

    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    pref_manager = PreferenceTopicManager([_preference_topic("pref_setup_coffee")])
    proc_manager = ProceduralTopicManager([])

    monkeypatch.setattr(
        "miletalk.evaluation.cases.topic_lifecycle.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.evaluation.cases.topic_lifecycle.get_procedural_topic_manager",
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
        "miletalk.evaluation.cases.topic_lifecycle.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.evaluation.cases.topic_lifecycle.get_procedural_topic_manager",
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
        "miletalk.evaluation.cases.topic_lifecycle.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.evaluation.cases.topic_lifecycle.get_procedural_topic_manager",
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
    from miletalk.evaluation.cases.answer_specs import ProceduralAnswerSpec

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
    from miletalk.evaluation.cases.answer_specs import ProceduralAnswerSpec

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
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec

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


def test_pipeline_replay_spec_hint_matches_current_stage_payload(tmp_path):
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec, ScheduleAnswerSpec

    clear_schedule_test_bindings_registry()
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        ScheduleAnswerSpec(
            answer_spec_id="schedule-001:schedule:setup",
            test_id="schedule-001",
            pre_schedule_id="pre-001",
            memory_topic_id="airport_dropoff_person",
            event_time="2024-06-20T12:52:00",
            event_description="drop off my cousin at the airport",
            canonical_slots={"flight": "Coastline Air CA9083"},
        ),
        PreferenceAnswerSpec(
            answer_spec_id="pref-001:preference:setup",
            test_id="pref-001",
            topic_id="pref_setup_water_brand",
            lifecycle_stage="setup",
            canonical_value="I just fill a reusable bottle from my tap filter at home",
        ),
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
                test_id="schedule-001",
                role=TestSessionRole.SETUP,
                is_primary=False,
                topic_id="airport_dropoff_person",
                payload_kind="schedule",
                lifecycle_stage="setup",
                answer_spec_id="schedule-001:schedule:setup",
            ),
            SessionTestBinding(
                test_id="pref-001",
                role=TestSessionRole.SETUP,
                is_primary=False,
                topic_id="pref_setup_water_brand",
                payload_kind="preference",
                lifecycle_stage="setup",
                answer_spec_id="pref-001:preference:setup",
            ),
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[
            Stage(description="schedule_setup: Tell Mibi about the airport drop-off."),
            Stage(description="preference_setup: Tell Mibi your water preference."),
        ],
    )
    ctx = pipeline._init_session_context(
        script=script,
        session_id=2,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )

    pipeline._inject_setup_spec_hint(ctx, "schedule_setup: Tell Mibi about the airport drop-off.")

    assert len(ctx.confirmed_memories) == 1
    hint = ctx.confirmed_memories[0]["ground_truth_summary"]
    assert "Coastline Air CA9083" in hint
    assert "reusable bottle" not in hint


def test_pipeline_replay_injects_update_spec_hint(tmp_path):
    from miletalk.evaluation.cases.answer_specs import MemoryUpdateAnswerSpec

    clear_schedule_test_bindings_registry()
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        MemoryUpdateAnswerSpec(
            answer_spec_id="proc-update-001:procedural:update",
            test_id="proc-update-001",
            topic_id="proc_setup_morning",
            update_category="procedural",
            base_spec_id="proc-base-001:procedural:setup",
            new_canonical_steps=[
                "Set the AC to 20 degrees with fan on level 5",
                "Play the coffee roasting podcast I saved",
                "Navigate to Oakmere Pavilion avoiding overpasses",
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
        scenario=Scenario(id="scene_commute_morning", name="Morning Commute", interval=30),
        start_time=datetime(2025, 1, 2, 8, 0, 0),
        end_time=datetime(2025, 1, 2, 8, 30, 0),
    )
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="proc-update-001",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_morning_update",
                payload_kind="procedural",
                lifecycle_stage="update",
                answer_spec_id="proc-update-001:procedural:update",
            )
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[Stage(description="procedural_update: Tell Mibi the new morning routine.")],
    )
    ctx = pipeline._init_session_context(
        script=script,
        session_id=5,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )

    pipeline._inject_setup_spec_hint(ctx, "procedural_update: Tell Mibi the new morning routine.")

    assert len(ctx.confirmed_memories) == 1
    assert "Set the AC to 20 degrees" in ctx.confirmed_memories[0]["ground_truth_summary"]
    assert "Navigate to Oakmere Pavilion avoiding overpasses" in ctx.confirmed_memories[0]["ground_truth_summary"]


def test_pipeline_trigger_feedback_checks_non_first_primary_binding(tmp_path):
    from miletalk.evaluation.cases.answer_specs import AvoidanceAnswerSpec, MemoryUpdateAnswerSpec

    clear_schedule_test_bindings_registry()
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        AvoidanceAnswerSpec(
            answer_spec_id="avoid-001:avoidance:recall",
            test_id="avoid-001",
            false_memory_description="the planetarium gift shop visited last week",
            false_memory_category="navigation",
        ),
        MemoryUpdateAnswerSpec(
            answer_spec_id="proc-update-001:procedural:update",
            test_id="proc-update-001",
            topic_id="proc_setup_morning",
            update_category="procedural",
            base_spec_id="proc-base-001:procedural:setup",
            new_canonical_steps=[
                "Set the AC to 20 degrees with fan on level 5",
                "Play the coffee roasting podcast I saved",
                "Navigate to Oakmere Pavilion avoiding overpasses",
            ],
        ),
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
                test_id="avoid-001",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="avoidance_topic:avoid-001",
                payload_kind="avoidance",
                lifecycle_stage="recall",
                answer_spec_id="avoid-001:avoidance:recall",
            ),
            SessionTestBinding(
                test_id="proc-update-001",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_morning_update",
                payload_kind="procedural",
                lifecycle_stage="update",
                answer_spec_id="proc-update-001:procedural:update",
            ),
        ],
    )
    script = Script(
        schedule=sched,
        topics=[],
        stages=[
            Stage(description="avoidance: Ask about a false memory."),
            Stage(description="procedural_update: Tell Mibi the new morning routine."),
        ],
    )
    ctx = pipeline._init_session_context(
        script=script,
        session_id=5,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )

    pipeline._detect_trigger_and_accumulate(
        ctx,
        "procedural_update: Tell Mibi the new morning routine.",
        Turn(id=3, speaker="assistant", text="Got it, updated."),
    )

    assert len(ctx.confirmed_memories) == 1
    assert ctx.confirmed_memories[0]["trigger_type"] == "memory_update"
    assert "Set the AC to 20 degrees" in ctx.confirmed_memories[0]["ground_truth_summary"]


def test_pipeline_reasoning_trigger_prefers_compiled_spec_over_payload_fallback(tmp_path):
    from types import SimpleNamespace

    from miletalk.core.answer_store import AnswerStore
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec, ReasoningAnswerSpec

    answer_store = AnswerStore(tmp_path / "answers")
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        answer_store=answer_store,
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        PreferenceAnswerSpec(
            answer_spec_id="reasoning-001:preference:setup:reasoning_music_rock_beatles",
            test_id="reasoning-001",
            topic_id="reasoning_music_rock_beatles",
            lifecycle_stage="setup",
            canonical_value="I have always loved The Beatles.",
            render_hints=[],
        ),
        PreferenceAnswerSpec(
            answer_spec_id="reasoning-001:preference:setup:reasoning_music_rock_linkin_park",
            test_id="reasoning-001",
            topic_id="reasoning_music_rock_linkin_park",
            lifecycle_stage="setup",
            canonical_value="Linkin Park keeps me awake on long drives.",
            render_hints=[],
        ),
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
    assert "I have always loved The Beatles" in summary
    assert "Linkin Park keeps me awake" in summary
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


def test_pipeline_writes_partial_artifacts_when_session_generation_fails(tmp_path, monkeypatch):
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="1 Home Road",
    )
    script_1 = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_one", name="Scene One", interval=30),
            start_time=datetime(2025, 1, 1, 8, 0, 0),
            end_time=datetime(2025, 1, 1, 8, 30, 0),
        ),
        stages=[Stage(description="stage one")],
    )
    script_2 = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_two", name="Scene Two", interval=30),
            start_time=datetime(2025, 1, 2, 8, 0, 0),
            end_time=datetime(2025, 1, 2, 8, 30, 0),
        ),
        stages=[Stage(description="stage two")],
    )
    workload_path = tmp_path / "workload.json"
    WorkloadBundle.from_pipeline(
        user_profile=profile,
        scripts_by_session={1: script_1, 2: script_2},
        config={"number_of_groups": 2, "session_count": 2},
    ).save(workload_path)

    output_manager = OutputManager(base_dir=tmp_path / "output", mode="run")
    output_manager.save_run_manifest(
        run_mode="benchmark-replay",
        assistant_type="carmenta",
        workload_path=str(workload_path),
    )
    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        output_manager=output_manager,
        enable_console=False,
    )

    def _fake_generate_session(*, script, session_id, total_sessions, user_profile, enable_navigation_recording=True):
        if session_id == 1:
            return Session(
                id=session_id,
                started_at=datetime(2025, 1, 1, 8, 0, 0),
                script=script,
                turns=[Turn(id=1, speaker="user", text="done")],
            )

        aborted = Session(
            id=session_id,
            started_at=datetime(2025, 1, 2, 8, 0, 0),
            script=script,
            turns=[Turn(id=1, speaker="user", text="before failure")],
        )
        pipeline._active_session_context = SimpleNamespace(
            session=aborted,
            session_id=session_id,
            turn_id=1,
        )
        raise RuntimeError("quota exhausted")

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
        review_results[session_id] = {
            "session_id": session_id,
            "reviews": [],
            "session_summary": None,
        }
        return user_profile

    monkeypatch.setattr(pipeline, "generate_session", _fake_generate_session)
    monkeypatch.setattr(pipeline, "_post_session_processing", _fake_post_session_processing)

    with pytest.raises(RuntimeError, match="quota exhausted"):
        pipeline.run(str(workload_path))

    run_dir = output_manager.output_dir
    conversation = json.loads((run_dir / "conversation.json").read_text(encoding="utf-8"))
    reviews = json.loads((run_dir / "reviews.json").read_text(encoding="utf-8"))
    manifest = json.loads((run_dir / "run_manifest.json").read_text(encoding="utf-8"))
    error_report = json.loads((run_dir / "error.json").read_text(encoding="utf-8"))
    scoring_report = json.loads((run_dir / "scoring_report.json").read_text(encoding="utf-8"))
    case_scores = json.loads((run_dir / "case_scores.json").read_text(encoding="utf-8"))

    assert [session["id"] for session in conversation["sessions"]] == [1, 2]
    assert conversation["sessions"][1]["terminated_early"] is True
    assert "RuntimeError" in conversation["sessions"][1]["termination_reason"]
    assert reviews["total_sessions"] == 1
    assert manifest["status"] == "failed_partial"
    assert manifest["completed_sessions"] == 1
    assert manifest["total_sessions"] == 2
    assert manifest["failed_session_id"] == 2
    assert manifest["last_turn_id"] == 1
    assert manifest["scoring_written"] is True
    assert error_report["error"]["type"] == "RuntimeError"
    assert scoring_report["total_cases"] == 0


def test_pipeline_calls_external_assistant_session_lifecycle_with_simulated_time(tmp_path, monkeypatch):
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="1 Home Road",
    )
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_one", name="Scene One", interval=30),
            start_time=datetime(2025, 1, 1, 8, 0, 0),
            end_time=datetime(2025, 1, 1, 8, 30, 0),
        ),
        stages=[Stage(description="stage one")],
    )
    workload_path = tmp_path / "workload.json"
    WorkloadBundle.from_pipeline(
        user_profile=profile,
        scripts_by_session={1: script},
        config={"number_of_groups": 1, "session_count": 1},
    ).save(workload_path)

    assistant = LifecycleRecordingAssistant()
    pipeline = EvaluationPipeline(
        assistant=assistant,
        enable_console=False,
    )

    def _fake_generate_session(*, script, session_id, total_sessions, user_profile, enable_navigation_recording=True):
        return Session(
            id=session_id,
            started_at=script.schedule.start_time,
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

    pipeline.run(str(workload_path))

    assert assistant.started == [("1", datetime(2025, 1, 1, 8, 0, 0))]
    assert assistant.ended == [datetime(2025, 1, 1, 8, 30, 0)]


def test_pipeline_fails_fast_when_external_assistant_reset_fails(tmp_path):
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="1 Home Road",
    )
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_one", name="Scene One", interval=30),
            start_time=datetime(2025, 1, 1, 8, 0, 0),
        ),
        stages=[Stage(description="stage one")],
    )
    workload_path = tmp_path / "workload.json"
    WorkloadBundle.from_pipeline(
        user_profile=profile,
        scripts_by_session={1: script},
        config={"number_of_groups": 1, "session_count": 1},
    ).save(workload_path)

    pipeline = EvaluationPipeline(
        assistant=ResetFailingAssistant(),
        enable_console=False,
    )

    with pytest.raises(RuntimeError, match="Failed to reset assistant state"):
        pipeline.run(str(workload_path))


def test_assistant_response_metadata_is_preserved_on_turn():
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_one", name="Scene One", interval=30),
            start_time=datetime(2025, 1, 1, 8, 0, 0),
        ),
        stages=[Stage(description="stage one")],
    )
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="1 Home Road",
    )
    pipeline = EvaluationPipeline(
        assistant=MetadataAssistant(),
        enable_console=False,
    )
    ctx = pipeline._init_session_context(script, 1, 1, profile, True)
    user_turn = Turn(id=1, speaker="user", text="hello")

    assistant_turn, _ = pipeline._generate_assistant_turn(
        ctx,
        current_stage="stage one",
        stage_index=0,
        memories=[],
        user_turn=user_turn,
        recaller_callbacks=None,
        assistant_callbacks=None,
        _current_stage_str="stage one",
    )

    assert assistant_turn.metadata == {
        "memory_backend": "rag",
        "retrieval_status": "empty_index",
    }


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
    from miletalk.evaluation.runtime import _prefill_route_for_script
    from miletalk.core.models import Location

    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="s1", name="通勤", interval=30),
        ),
        stages=[
            Stage(
                description="出发",
                location=Location(type="home", name="家", address="1 Home Road", coordinates=(120.0, 30.0)),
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
    assert script.stages[0].location is not None
    assert script.stages[0].location.address == "1 Home Road"


def _runtime_pipeline_without_constructor():
    pipeline = EvaluationPipeline.__new__(EvaluationPipeline)
    pipeline.formatter = None
    pipeline._workload_path = "output/workloads/frozen/workload.json"
    pipeline._navigation_waypoints_filled = False
    pipeline._get_origin_info = lambda origin_type, user_profile: ((120.0, 30.0), "家")
    return pipeline


def test_replay_session_context_does_not_treat_origin_only_location_as_frozen_route():
    from miletalk.environment.state.navigation_state import (
        are_waypoints_filled,
        get_stage_locations,
        reset_navigation_state,
    )

    reset_navigation_state()
    pipeline = _runtime_pipeline_without_constructor()
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="s1", name="Mall", interval=30),
            start_time=datetime(2024, 6, 18, 12, 0, 0),
            end_time=datetime(2024, 6, 18, 12, 30, 0),
        ),
        origin_type="home",
        stages=[
            Stage(
                description="wake up",
                location=Location(type="home", name="Home", coordinates=(120.0, 30.0)),
            ),
            Stage(description="drive"),
            Stage(description="arrive"),
        ],
    )

    pipeline._init_session_context(
        script=script,
        session_id=1,
        total_sessions=1,
        user_profile=UserProfile(
            name="Test User",
            gender="male",
            city="Bramleigh",
            home_address="1 Home Road, Bramleigh",
        ),
        enable_navigation_recording=True,
    )

    assert pipeline._navigation_waypoints_filled is False
    assert are_waypoints_filled() is False
    assert len(get_stage_locations()) == 1


def test_replay_session_context_activates_complete_frozen_route_locations():
    from miletalk.environment.state.navigation_state import (
        advance_stage,
        are_waypoints_filled,
        get_current_location,
        get_stage_locations,
        reset_navigation_state,
    )

    reset_navigation_state()
    pipeline = _runtime_pipeline_without_constructor()
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="s1", name="Mall", interval=30),
            start_time=datetime(2024, 6, 18, 12, 0, 0),
            end_time=datetime(2024, 6, 18, 12, 30, 0),
        ),
        origin_type="home",
        stages=[
            Stage(
                description="wake up",
                location=Location(type="home", name="Home", coordinates=(120.0, 30.0)),
            ),
            Stage(
                description="drive",
                location=Location(type="route", name="Midpoint", coordinates=(120.1, 30.1)),
            ),
            Stage(
                description="arrive",
                location=Location(type="destination", name="Mall", coordinates=(120.2, 30.2)),
            ),
        ],
    )

    pipeline._init_session_context(
        script=script,
        session_id=1,
        total_sessions=1,
        user_profile=UserProfile(
            name="Test User",
            gender="male",
            city="Bramleigh",
            home_address="1 Home Road, Bramleigh",
        ),
        enable_navigation_recording=True,
    )

    assert pipeline._navigation_waypoints_filled is True
    assert are_waypoints_filled() is True
    assert len(get_stage_locations()) == 3

    advance_stage()
    assert get_current_location().name == "Midpoint"


def test_location_planner_resolves_parcel_pickup_alias():
    """scenario 的通用目的地应能落到 sandbox 中的可导航 POI。"""
    from miletalk.evaluation.workload_build.location_planner import LocationPlannerAgent

    planner = LocationPlannerAgent.__new__(LocationPlannerAgent)
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="Heathrow Highmarsh Residences (332 Bexworth Lane, Calbridge District, Bramleigh)",
    )

    location = planner._search_poi_destination("parcel pickup point", profile)

    assert location is not None
    assert location.coordinates is not None
    assert location.address


def test_location_planner_prefers_exact_named_destination_over_nearby_fuzzy_match():
    from miletalk.evaluation.workload_build.location_planner import LocationPlannerAgent

    planner = LocationPlannerAgent.__new__(LocationPlannerAgent)
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="Heathrow Highmarsh Residences (332 Bexworth Lane, Calbridge District, Bramleigh)",
    )

    location = planner._search_poi_destination("Eastlake Glen", profile)

    assert location is not None
    assert location.name == "Eastlake Glen"
    assert location.coordinates is not None


def test_location_planner_resolves_random_destination_without_llm():
    from miletalk.evaluation.workload_build.location_planner import LocationPlannerAgent

    planner = LocationPlannerAgent.__new__(LocationPlannerAgent)
    profile = UserProfile(
        name="Test User",
        gender="male",
        city="Bramleigh",
        home_address="Heathrow Highmarsh Residences (332 Bexworth Lane, Calbridge District, Bramleigh)",
    )
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(
                id="scene_temporal_conflict_maintenance",
                name="Schedule Conflict",
                interval=30,
                origin="home",
                destination="random",
            )
        ),
        stages=[Stage(description="start"), Stage(description="finish")],
    )

    planned = planner.plan_locations(script.schedule.scenario, script, profile)

    assert planned.stages[-1].location is not None
    assert planned.stages[-1].location.coordinates is not None
    assert planned.resolved_destination is not None
