from datetime import date, datetime
from importlib import import_module
import importlib.util
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType
from miletalk.core.answer_store import AnswerStore, ScheduleAnswer, SourcedText
from miletalk.core.models import MemorySchedule, Scenario, Script, Session, UserProfile
from miletalk.evaluation.agents.reviewer import reviewer
from miletalk.evaluation.pipeline import EvaluationPipeline


class DummyAssistant:
    assistant_type = AssistantType.CARMENTA


def _schedule_answer(pre_schedule_id: str) -> ScheduleAnswer:
    event_time = datetime(2025, 1, 10, 14, 0, 0)
    return ScheduleAnswer(
        pre_schedule_id=pre_schedule_id,
        sourced_texts=[
            SourcedText(
                text="明天下午两点要去看牙医。",
                session_id=1,
                turn_id=1,
                speaker="user",
            )
        ],
        pre_memories_description="牙医预约",
        memory_topic_time=event_time,
        session_id=1,
        created_at=event_time,
    )


def test_conflict_builder_creates_exact_overlap_spec():
    assert importlib.util.find_spec("miletalk.evaluation.conflict_builder") is not None
    conflict_builder = import_module("miletalk.evaluation.conflict_builder")
    assert hasattr(conflict_builder, "build_conflict_spec")

    scenario = Scenario(id="scene_temporal_conflict_appointment", name="日程冲突-医疗预约", interval=30)
    answer = _schedule_answer("pre_1")
    spec = conflict_builder.build_conflict_spec(answer, scenario)

    assert spec.conflict_type == "overlap"
    assert spec.existing_start == answer.memory_topic_time
    assert spec.candidate_start == answer.memory_topic_time
    assert spec.candidate_end == spec.existing_end


def test_pipeline_attaches_conflict_spec_to_scenario_info(tmp_path):
    assert importlib.util.find_spec("miletalk.evaluation.conflict_builder") is not None
    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_schedule_answer(_schedule_answer("pre_1"))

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
    scenario = Scenario(
        id="scene_temporal_conflict_appointment",
        name="Schedule Conflict - Medical Appointment",
        interval=30,
        primary_capability="C2",
    )
    script = Script(
        schedule=MemorySchedule(
            scenario=scenario,
            related_pre_schedule_id="pre_1",
            start_time=datetime(2025, 1, 11, 10, 0, 0),
            end_time=datetime(2025, 1, 11, 10, 30, 0),
        ),
        topics=[],
        origin_type="home",
    )

    ctx = pipeline._init_session_context(
        script=script,
        session_id=2,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )

    assert "conflict_spec" in ctx.scenario_info
    assert ctx.scenario_info["conflict_spec"]["conflict_type"] == "overlap"


def test_pipeline_attaches_conflict_spec_from_compiled_schedule_spec(tmp_path):
    from miletalk.core.models import SessionTestBinding, TestSessionRole
    from miletalk.evaluation.testchain.answer_specs import ScheduleAnswerSpec
    from miletalk.evaluation.testchain.resolver import set_schedule_test_bindings

    pipeline = EvaluationPipeline(
        assistant=DummyAssistant(),
        enable_console=False,
    )
    pipeline._workload_path = str(tmp_path / "workload.json")
    pipeline._compiled_answer_specs = [
        ScheduleAnswerSpec(
            answer_spec_id="tc_sched:schedule:recall",
            test_id="tc_sched",
            pre_schedule_id="pre_1",
            memory_topic_id="schedule_topic:dental",
            event_time="2025-01-10T14:00:00",
            event_description="Dental appointment",
            canonical_slots={"location": "Clearwater Dental Clinic"},
            render_constraints=[],
        )
    ]

    user_profile = UserProfile(
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )
    scenario = Scenario(
        id="scene_temporal_conflict_appointment",
        name="Schedule Conflict - Medical Appointment",
        interval=30,
        primary_capability="C2",
    )
    schedule = MemorySchedule(
        scenario=scenario,
        related_pre_schedule_id="pre_1",
        start_time=datetime(2025, 1, 11, 10, 0, 0),
        end_time=datetime(2025, 1, 11, 10, 30, 0),
    )
    set_schedule_test_bindings(
        schedule.id,
        [
            SessionTestBinding(
                test_id="tc_sched",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="schedule_topic:dental",
                payload_kind="schedule",
                lifecycle_stage="recall",
                answer_spec_id="tc_sched:schedule:recall",
            )
        ],
    )
    script = Script(
        schedule=schedule,
        topics=[],
        origin_type="home",
    )

    ctx = pipeline._init_session_context(
        script=script,
        session_id=2,
        total_sessions=5,
        user_profile=user_profile,
        enable_navigation_recording=False,
    )

    assert "conflict_spec" in ctx.scenario_info
    assert ctx.scenario_info["conflict_spec"]["conflict_type"] == "overlap"
    assert "2025-01-10 14:00" in ctx.scenario_info["description"]
