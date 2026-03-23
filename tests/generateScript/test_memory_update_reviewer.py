from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.answer_store import AnswerStore, MemoryUpdateAnswer, PreferenceAnswer, SourcedText
from miletalk.core.models import (
    Conversation,
    PreferenceTopic,
    ProceduralTopic,
    Scenario,
    Script,
    Session,
    Stage,
    StandardSchedule,
    Turn,
    UserProfile,
    SessionTestBinding,
    TestSessionRole,
)
from miletalk.evaluation.testchain.resolver import set_schedule_test_bindings
from miletalk.evaluation.agents.reviewer import reviewer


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


def _procedural_answer(topic_id: str, text: str, session_id: int) -> PreferenceAnswer:
    return PreferenceAnswer(
        topic_id=topic_id,
        sourced_texts=[_sourced_text(text, session_id=session_id)],
        topic_name="夜间停车流程",
        topic_description="记录夜间停车前的检查流程",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def _memory_update_answer(target_id: str) -> MemoryUpdateAnswer:
    return MemoryUpdateAnswer(
        update_id="update-1",
        update_category="preference",
        target_id=target_id,
        topic_name="咖啡偏好",
        topic_description="记录默认咖啡偏好",
        old_sourced_texts=[_sourced_text("以前默认拿铁", session_id=1)],
        new_sourced_texts=[_sourced_text("现在默认美式", session_id=3)],
        action="replace",
        session_id=3,
        created_at=datetime(2025, 1, 1, 8, 30, 0),
    )


def test_reviewer_uses_updated_truth_for_preference_recall(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(_memory_update_answer("pref_setup_coffee"))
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
    session = Session(
        id=1,
        started_at=datetime(2025, 1, 2, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="preference: 按习惯推荐咖啡")],
        ),
        turns=[],
    )

    ground_truth = reviewer._resolve_ground_truth(session, store)

    assert "现在默认美式" in ground_truth
    assert "以前默认拿铁" not in ground_truth


def test_reviewer_builds_versioned_truth_for_topic_level_verify(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(_memory_update_answer("pref_setup_coffee"))
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="tc_pref_verify",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="verify",
            )
        ],
    )
    session = Session(
        id=2,
        started_at=datetime(2025, 1, 3, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="memory_update_verify: 按现在偏好推荐")],
        ),
        turns=[],
    )

    ground_truth = reviewer._resolve_ground_truth(session, store)

    assert "以前默认拿铁" in ground_truth
    assert "现在默认美式" in ground_truth


def test_reviewer_extracts_memory_update_verify_stage_as_trigger():
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="tc_pref_verify",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="verify",
            )
        ],
    )
    session = Session(
        id=3,
        started_at=datetime(2025, 1, 4, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="memory_update_verify: 按现在偏好推荐")],
        ),
        turns=[
            Turn(id=1, speaker="user", text="帮我推荐咖啡", stage_description="memory_update_verify: 按现在偏好推荐"),
            Turn(id=1, speaker="assistant", text="给你点一杯美式", stage_description="memory_update_verify: 按现在偏好推荐"),
        ],
    )

    trigger_turns = reviewer._extract_trigger_turns(session)

    assert len(trigger_turns) == 1
    assert trigger_turns[0]["stage"].startswith("memory_update_verify:")


def test_reviewer_known_preferences_uses_updated_truth(tmp_path, monkeypatch):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(_memory_update_answer("pref_setup_coffee"))

    captured_payload = {}

    class DummyChain:
        def invoke(self, payload, config=None):
            captured_payload.update(payload)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": 1,
                    "tool_statistics": {
                        "correct_calls": 0,
                        "error_calls": 0,
                        "missed_calls": 0,
                        "tool_unavailable": 0,
                        "total_tool_scenes": 0,
                    },
                    "memory_errors": 0,
                    "common_issues": [],
                    "overall_assessment": "ok",
                },
            }

    monkeypatch.setattr(reviewer, "chain", DummyChain())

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
    session = Session(
        id=4,
        started_at=datetime(2025, 1, 5, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="preference: 按习惯推荐咖啡")],
        ),
        turns=[
            Turn(id=1, speaker="user", text="帮我推荐咖啡", stage_description="preference: 按习惯推荐咖啡"),
            Turn(id=1, speaker="assistant", text="给你来杯美式", stage_description="preference: 按习惯推荐咖啡"),
        ],
    )
    conversation = Conversation(id=1, sessions=[session])
    user_profile = UserProfile(
        name="张伟",
        gender="男",
        city="上海",
        home_address="家",
        work_address="公司",
    )

    reviewer.review(
        session=session,
        conversation=conversation,
        user_profile=user_profile,
        answer_store=store,
    )

    assert "现在默认美式" in captured_payload["known_preferences"]
    assert "以前默认拿铁" not in captured_payload["known_preferences"]


def test_reviewer_prefers_primary_test_binding_when_multiple_recall_topics_exist(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "咖啡喝美式", session_id=1))
    store.save_preference_answer(_procedural_answer("proc_setup_evening", "先看后视镜，再拉手刹", session_id=2))

    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="proc-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_evening",
                payload_kind="procedural",
                lifecycle_stage="recall",
            ),
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.SUPPORTING,
                is_primary=False,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
            ),
        ],
    )
    session = Session(
        id=5,
        started_at=datetime(2025, 1, 6, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_recall_coffee",
                    name="咖啡偏好回忆",
                    description="触发咖啡偏好",
                ),
                ProceduralTopic(
                    id="proc_recall_evening",
                    name="下班流程回忆",
                    description="触发下班流程",
                ),
            ],
            stages=[Stage(description="procedural: 执行夜间停车流程")],
        ),
        turns=[],
    )

    ground_truth = reviewer._resolve_ground_truth(session, store)

    assert "先看后视镜，再拉手刹" in ground_truth
    assert "咖啡喝美式" not in ground_truth


def test_reviewer_extract_trigger_turns_only_for_primary_test_binding():
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="proc-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_evening",
                payload_kind="procedural",
                lifecycle_stage="recall",
            ),
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.SUPPORTING,
                is_primary=False,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
            ),
        ],
    )
    session = Session(
        id=6,
        started_at=datetime(2025, 1, 7, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_recall_coffee",
                    name="咖啡偏好回忆",
                    description="触发咖啡偏好",
                ),
                ProceduralTopic(
                    id="proc_recall_evening",
                    name="下班流程回忆",
                    description="触发下班流程",
                ),
            ],
            stages=[
                Stage(description="preference: 按习惯推荐咖啡"),
                Stage(description="procedural: 执行夜间停车流程"),
            ],
        ),
        turns=[
            Turn(id=1, speaker="user", text="想喝点咖啡", stage_description="preference: 按习惯推荐咖啡"),
            Turn(id=1, speaker="assistant", text="给你来杯美式", stage_description="preference: 按习惯推荐咖啡"),
            Turn(id=2, speaker="user", text="帮我做停车前检查", stage_description="procedural: 执行夜间停车流程"),
            Turn(id=2, speaker="assistant", text="先看后视镜，再拉手刹", stage_description="procedural: 执行夜间停车流程"),
        ],
    )

    trigger_turns = reviewer._extract_trigger_turns(session)

    assert len(trigger_turns) == 1
    assert trigger_turns[0]["stage"].startswith("procedural:")
