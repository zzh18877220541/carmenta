from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType
from miletalk.core.answer_store import AnswerStore, MemoryUpdateAnswer, PreferenceAnswer, SourcedText
from miletalk.core.models import (
    Stage,
    PreferenceRecallTopic,
    PreferenceTopic,
    UserProfile,
    Scenario,
    Script,
    Session,
    StandardSchedule,
)
from miletalk.core.preference_manager import PreferenceTopicManager, ProceduralTopicManager
from miletalk.evaluation.pipeline import EvaluationPipeline


class DummyAssistant:
    assistant_type = AssistantType.CARMENTA


def _sourced_text(text: str, session_id: int, turn_id: int = 1) -> SourcedText:
    return SourcedText(text=text, session_id=session_id, turn_id=turn_id, speaker="user")


def _preference_answer(topic_id: str, text: str, session_id: int) -> PreferenceAnswer:
    return PreferenceAnswer(
        topic_id=topic_id,
        sourced_texts=[_sourced_text(text, session_id=session_id)],
        topic_name="咖啡偏好",
        topic_description="记录默认咖啡偏好",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def _memory_update_answer(topic_id: str, old_text: str, new_text: str, session_id: int, category: str) -> MemoryUpdateAnswer:
    return MemoryUpdateAnswer(
        update_id=f"{topic_id}-update-{session_id}",
        update_category=category,
        target_id=topic_id,
        base_ref=topic_id,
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
    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    pref_manager = PreferenceTopicManager([_preference_topic("pref_setup_coffee")])
    proc_manager = ProceduralTopicManager([])

    monkeypatch.setattr(
        "miletalk.core.preference_manager.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.core.preference_manager.get_procedural_topic_manager",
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
            ),
            topics=["pref_recall_coffee"],
        ),
        turns=[],
    )
    pipeline._apply_topic_manager_lifecycle(recall_session)

    assert [topic.id for topic in pref_manager.get_updatable_topics()] == ["pref_setup_coffee"]


def test_pipeline_applies_update_lifecycle_from_topic_ids(monkeypatch, tmp_path):
    answer_store = AnswerStore(tmp_path / "answers")
    answer_store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    pref_manager = PreferenceTopicManager([_preference_topic("pref_setup_coffee")])
    pref_manager.unlock("pref_setup_coffee")
    pref_manager.mark_recalled("pref_setup_coffee")
    proc_manager = ProceduralTopicManager([])

    monkeypatch.setattr(
        "miletalk.core.preference_manager.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.core.preference_manager.get_procedural_topic_manager",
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
            ),
            topics=["pref_setup_coffee_update"],
        ),
        turns=[],
    )
    pipeline._apply_topic_manager_lifecycle(update_session)

    assert pref_manager.get_updatable_topics() == []


def test_pipeline_injects_updated_procedural_truth_into_recall_context(tmp_path):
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
        ),
        topics=["proc_recall_evening"],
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
