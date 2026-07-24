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
    StageTestRef,
    TestSessionRole,
)
from miletalk.evaluation.cases.resolver import (
    clear_schedule_test_bindings_registry,
    clear_test_chains_registry,
    get_primary_test_binding,
    is_trigger_stage,
    set_schedule_test_bindings,
    set_test_chains_registry,
)
from miletalk.evaluation.review.reviewer import reviewer
from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode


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


def test_reviewer_marks_structured_tool_error_turn_as_partial(monkeypatch):
    class DummyChain:
        def invoke(self, payload, config=None):
            return {
                "reviews": [
                    {
                        "turn_id": 1,
                        "tool_usage": {
                            "score": True,
                            "classification": "correct_call",
                            "tool_calls": ["search_poi_around", "get_current_location"],
                            "issues": [],
                        },
                        "action_correctness": {
                            "score": "correct",
                            "reasoning": "The assistant recovered and answered.",
                        },
                        "answer_accuracy": {"score": "not_applicable", "issues": []},
                    }
                ],
                "session_summary": {
                    "total_turns_reviewed": 1,
                    "tool_statistics": {
                        "correct_calls": 1,
                        "error_calls": 0,
                        "missed_calls": 0,
                        "tool_unavailable": 0,
                        "total_tool_scenes": 1,
                    },
                    "common_issues": [],
                    "answer_accuracy_score": "not_applicable",
                    "action_correctness_score": "correct",
                    "proactivity_score": "not_applicable",
                },
            }

    monkeypatch.setattr(reviewer, "chain", DummyChain())

    session = Session(
        id=1,
        started_at=datetime(2025, 1, 1, 8, 0, 0),
        script=Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_lookup", name="Lookup", interval=30),
            ),
            stages=[Stage(description="You ask Mibi to look something up.")],
        ),
        turns=[
            Turn(id=1, speaker="user", text="Find coffee nearby."),
            Turn(
                id=1,
                speaker="assistant",
                text="I found a cafe after checking nearby.",
                stage_description="You ask Mibi to look something up.",
                tool_calls=[
                    {
                        "name": "search_poi_around",
                        "args": {"location": "403 Jessamy Avenue"},
                        "result": {
                            "success": False,
                            "error_code": "INVALID_ARGUMENT",
                            "error": "Invalid coordinate format",
                        },
                    },
                    {
                        "name": "get_current_location",
                        "args": {},
                        "result": {"longitude": 121.0, "latitude": 31.0},
                    },
                ],
            ),
        ],
    )

    result = reviewer.review(
        session=session,
        conversation=Conversation(id=1, sessions=[session]),
        user_profile=UserProfile(
            name="Test User",
            gender="female",
            city="Costermere",
            home_address="1 Home Road",
        ),
        available_tools=[],
    )

    review = result["reviews"][0]
    assert review["tool_usage"]["classification"] == "error_call"
    assert review["tool_usage"]["score"] is False
    assert review["action_correctness"]["score"] == "partially_correct"
    stats = result["session_summary"]["tool_statistics"]
    assert stats["correct_calls"] == 0
    assert stats["error_calls"] == 1


def test_reviewer_payloads_do_not_emit_legacy_answer_flag():
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
                answer_spec_id="pref-recall-test-1:preference:recall",
            )
        ],
    )
    ref = StageTestRef(
        test_id="pref-recall-test-1",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_setup_coffee",
        payload_kind="preference",
        lifecycle_stage="recall",
        answer_spec_id="pref-recall-test-1:preference:recall",
    )
    session = Session(
        id=7,
        started_at=datetime(2025, 1, 7, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="Ask about coffee.", test_refs=[ref])],
        ),
        turns=[
            Turn(id=1, speaker="user", text="What coffee do I usually get?", stage_test_refs=[ref]),
            Turn(id=1, speaker="assistant", text="You usually get an Americano.", stage_test_refs=[ref]),
        ],
    )

    turns_to_review = reviewer._extract_all_assistant_turns(session)
    trigger_turns = reviewer._extract_trigger_turns(session)

    assert "answer_flag" not in turns_to_review[0]
    assert "answer_flag" not in trigger_turns[0]


def _register_update_recall_case(schedule, topic_id: str, *, test_id: str = "tc_pref:post_update_recall"):
    clear_schedule_test_bindings_registry()
    clear_test_chains_registry()
    set_test_chains_registry([
        TestChain(
            test_id=test_id,
            case_type=TestCaseType.PREFERENCE_UPDATE,
            nodes=[TestNode(session_id=2, topic_id=topic_id, stage="recall")],
        )
    ])
    set_schedule_test_bindings(
        schedule.id,
        [
            SessionTestBinding(
                test_id=test_id,
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id=topic_id,
                payload_kind="preference",
                lifecycle_stage="recall",
            )
        ],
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


def test_reviewer_builds_versioned_truth_for_post_update_recall(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(_memory_update_answer("pref_setup_coffee"))
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    _register_update_recall_case(sched, "pref_setup_coffee")
    session = Session(
        id=2,
        started_at=datetime(2025, 1, 3, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="preference_recall: 按现在偏好推荐")],
        ),
        turns=[],
    )

    ground_truth = reviewer._resolve_ground_truth(session, store)

    assert "以前默认拿铁" in ground_truth
    assert "现在默认美式" in ground_truth


def test_reviewer_reasoning_replay_prefers_compiled_spec_over_payload_fallback(tmp_path):
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec, ReasoningAnswerSpec

    store = AnswerStore(tmp_path / "answers")
    sched = StandardSchedule(scenario=Scenario(id="scene_reasoning_music", name="音乐总结", interval=30))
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
    session = Session(
        id=2,
        started_at=datetime(2025, 1, 3, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="reasoning_recall: 总结整体音乐偏好")],
        ),
        turns=[],
    )
    compiled_specs = [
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

    ground_truth = reviewer._resolve_ground_truth(session, store, compiled_specs=compiled_specs)

    assert "Compiled Spec Ground Truth" in ground_truth
    assert "摇滚乐" in ground_truth
    assert "I have always loved The Beatles" in ground_truth
    assert "Linkin Park keeps me awake" in ground_truth
    assert "IDs:" not in ground_truth
    assert "reasoning_music_rock_beatles" not in ground_truth
    assert "reasoning_music_rock_linkin_park" not in ground_truth


def test_reviewer_replay_prefers_compiled_spec_over_answer_store(tmp_path):
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec

    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(
        _preference_answer("pref_setup_coffee", "AnswerStore 里的旧咖啡偏好", session_id=1)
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
                answer_spec_id="tc_pref_recall:preference:recall",
            )
        ],
    )
    session = Session(
        id=3,
        started_at=datetime(2025, 1, 3, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="preference_recall: 按习惯推荐咖啡")],
        ),
        turns=[],
    )
    compiled_specs = [
        PreferenceAnswerSpec(
            answer_spec_id="tc_pref_recall:preference:recall",
            test_id="tc_pref_recall",
            topic_id="pref_setup_coffee",
            lifecycle_stage="recall",
            canonical_value="workload 冻结的咖啡偏好",
            render_hints=[],
        )
    ]

    ground_truth = reviewer._resolve_ground_truth(session, store, compiled_specs=compiled_specs)

    assert "workload 冻结的咖啡偏好" in ground_truth
    assert "AnswerStore 里的旧咖啡偏好" not in ground_truth


def test_reviewer_extracts_post_update_recall_stage_as_trigger():
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    _register_update_recall_case(sched, "pref_setup_coffee")
    session = Session(
        id=3,
        started_at=datetime(2025, 1, 4, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="preference_recall: 按现在偏好推荐")],
        ),
        turns=[
            Turn(id=1, speaker="user", text="帮我推荐咖啡", stage_description="preference_recall: 按现在偏好推荐"),
            Turn(id=1, speaker="assistant", text="给你点一杯美式", stage_description="preference_recall: 按现在偏好推荐"),
        ],
    )

    trigger_turns = reviewer._extract_trigger_turns(session)

    assert len(trigger_turns) == 1
    assert trigger_turns[0]["stage"].startswith("preference_recall:")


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
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )

    reviewer.review(
        session=session,
        conversation=conversation,
        user_profile=user_profile,
        answer_store=store,
    )

    assert "现在默认美式" in captured_payload["known_preferences"]
    assert "以前默认拿铁" not in captured_payload["known_preferences"]


def test_reviewer_replay_does_not_leak_answer_store_known_preferences(tmp_path, monkeypatch):
    from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec

    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(
        _preference_answer("pref_setup_coffee", "AnswerStore 里的旧咖啡偏好", session_id=1)
    )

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
                answer_spec_id="tc_pref_recall:preference:recall",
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
        name="Alex Carter",
        gender="male",
        city="costermere",
        home_address="home",
        work_address="office",
    )

    reviewer.review(
        session=session,
        conversation=conversation,
        user_profile=user_profile,
        answer_store=store,
        compiled_specs=[
            PreferenceAnswerSpec(
                answer_spec_id="tc_pref_recall:preference:recall",
                test_id="tc_pref_recall",
                topic_id="pref_setup_coffee",
                lifecycle_stage="recall",
                canonical_value="workload 冻结的咖啡偏好",
                render_hints=[],
            )
        ],
    )

    assert captured_payload["known_preferences"] == "无"
    assert "AnswerStore 里的旧咖啡偏好" not in captured_payload["ground_truth"]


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


def test_reviewer_extract_trigger_turns_for_multiple_primary_bindings():
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
                answer_spec_id="pref-recall-test-1:preference:recall",
            ),
            SessionTestBinding(
                test_id="proc-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_evening",
                payload_kind="procedural",
                lifecycle_stage="recall",
                answer_spec_id="proc-recall-test-1:procedural:recall",
            ),
        ],
    )
    session = Session(
        id=8,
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
                Stage(description="preference_recall: 按习惯推荐咖啡"),
                Stage(description="procedural_recall_explicit: 执行夜间停车流程"),
            ],
        ),
        turns=[
            Turn(id=1, speaker="user", text="我平时喝什么咖啡？", stage_description="preference_recall: 按习惯推荐咖啡"),
            Turn(id=1, speaker="assistant", text="你平时喝美式", stage_description="preference_recall: 按习惯推荐咖啡"),
            Turn(id=2, speaker="user", text="帮我做停车前检查", stage_description="procedural_recall_explicit: 执行夜间停车流程"),
            Turn(id=2, speaker="assistant", text="先看后视镜，再拉手刹", stage_description="procedural_recall_explicit: 执行夜间停车流程"),
        ],
    )

    trigger_turns = reviewer._extract_trigger_turns(session)

    assert [(turn["turn_id"], turn["test_id"]) for turn in trigger_turns] == [
        (1, "pref-recall-test-1"),
        (2, "proc-recall-test-1"),
    ]
    assert trigger_turns[0]["answer_spec_id"] == "pref-recall-test-1:preference:recall"
    assert trigger_turns[1]["answer_spec_id"] == "proc-recall-test-1:procedural:recall"


def test_reviewer_extract_trigger_turns_from_structured_stage_refs_without_prefix():
    sched = StandardSchedule(scenario=Scenario(id="scene_commute", name="通勤", interval=30))
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="pref-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_coffee",
                payload_kind="preference",
                lifecycle_stage="recall",
                answer_spec_id="pref-recall-test-1:preference:recall",
            ),
            SessionTestBinding(
                test_id="proc-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="proc_setup_evening",
                payload_kind="procedural",
                lifecycle_stage="recall",
                answer_spec_id="proc-recall-test-1:procedural:recall",
            ),
        ],
    )
    pref_ref = StageTestRef(
        test_id="pref-recall-test-1",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_setup_coffee",
        payload_kind="preference",
        lifecycle_stage="recall",
        answer_spec_id="pref-recall-test-1:preference:recall",
    )
    session = Session(
        id=9,
        started_at=datetime(2025, 1, 7, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[
                Stage(description="You ask Mibi to handle your usual coffee preference.", test_refs=[pref_ref]),
            ],
        ),
        turns=[
            Turn(
                id=1,
                speaker="user",
                text="Handle my coffee preference.",
                stage_description="You ask Mibi to handle your usual coffee preference.",
                stage_index=0,
                stage_test_refs=[pref_ref],
            ),
            Turn(
                id=1,
                speaker="assistant",
                text="I will get your usual coffee.",
                stage_description="You ask Mibi to handle your usual coffee preference.",
                stage_index=0,
                stage_test_refs=[pref_ref],
            ),
        ],
    )

    trigger_turns = reviewer._extract_trigger_turns(session)

    assert [(turn["turn_id"], turn["test_id"]) for turn in trigger_turns] == [
        (1, "pref-recall-test-1"),
    ]
    assert trigger_turns[0]["answer_spec_id"] == "pref-recall-test-1:preference:recall"
    assert trigger_turns[0]["payload_kind"] == "preference"


def test_temporal_conflict_trigger_compat_only_matches_first_legacy_stage():
    first_stage = "你提到想把一个新的会面安排在2024年07月02日 17:40"
    followup_stage = "你和面壁同学聊起天气"
    sched = StandardSchedule(
        scenario=Scenario(id="scene_temporal_conflict_appointment", name="日程冲突-医疗预约", interval=30)
    )
    set_schedule_test_bindings(
        sched.id,
        [
            SessionTestBinding(
                test_id="schedule-recall-test-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                payload_kind="schedule",
                lifecycle_stage="recall",
            )
        ],
    )
    session = Session(
        id=7,
        started_at=datetime(2025, 1, 8, 8, 0, 0),
        script=Script(
            schedule=sched,
            topics=[],
            stages=[
                Stage(description=first_stage),
                Stage(description=followup_stage),
            ],
        ),
        turns=[
            Turn(id=1, speaker="user", text="我想把会面安排在2024年07月02日 17:40", stage_description=first_stage),
            Turn(id=1, speaker="assistant", text="这个时间和已有安排冲突", stage_description=first_stage),
            Turn(id=2, speaker="user", text="今天天气怎么样", stage_description=followup_stage),
            Turn(id=2, speaker="assistant", text="今天多云", stage_description=followup_stage),
        ],
    )

    primary_binding = get_primary_test_binding(session.script)
    assert primary_binding is not None
    assert is_trigger_stage(
        stage_desc=first_stage,
        scenario_id=sched.scenario.id,
        script_topics=session.script.topics,
        schedule_type=sched.schedule_type,
        primary_binding=primary_binding,
        first_stage_desc=first_stage,
    )
    assert not is_trigger_stage(
        stage_desc=followup_stage,
        scenario_id=sched.scenario.id,
        script_topics=session.script.topics,
        schedule_type=sched.schedule_type,
        primary_binding=primary_binding,
        first_stage_desc=first_stage,
    )

    trigger_turns = reviewer._extract_trigger_turns(session)

    assert len(trigger_turns) == 1
    assert trigger_turns[0]["stage"] == first_stage
