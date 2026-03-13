from datetime import datetime

from miletalk.core.models import (
    Conversation,
    Scenario,
    Script,
    Session,
    SessionTestBinding,
    StandardSchedule,
    TestSessionRole,
    Turn,
    UserProfile,
)
from miletalk.evaluation.agents.reviewer import reviewer
from miletalk.evaluation.scoring import MileTalkScorer, populate_case_metadata
from miletalk.evaluation.testchain.registry import TestCaseRegistry as RuntimeTestCaseRegistry
from miletalk.evaluation.testchain.resolver import get_primary_test_bindings


def _make_multi_case_script() -> Script:
    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        test_bindings=[
            SessionTestBinding(
                test_id="tc_pref",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id="pref_setup_user_nickname",
                payload_kind="preference",
                lifecycle_stage="recall",
            ),
            SessionTestBinding(
                test_id="tc_avoid",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                payload_kind="avoidance",
                case_payload={
                    "false_memory_description": "不存在的旅行计划",
                    "false_memory_category": "schedule",
                    "expected_behavior": "refuse",
                },
            ),
        ],
    )
    return Script(
        schedule=schedule,
        topics=["pref_recall_user_nickname"],
        stages=[],
        test_bindings=list(schedule.test_bindings),
    )


def test_resolver_returns_all_primary_test_bindings():
    script = _make_multi_case_script()

    primary_bindings = get_primary_test_bindings(script)

    assert [binding.test_id for binding in primary_bindings] == ["tc_pref", "tc_avoid"]


def test_populate_case_metadata_builds_multiple_case_metadata_items():
    script = _make_multi_case_script()

    populate_case_metadata(script, session_id=3)

    assert [item.case_id for item in script.case_metadata_items] == ["tc_pref", "tc_avoid"]
    assert [item.primary_case_type for item in script.case_metadata_items] == [
        "preference_recall",
        "avoidance",
    ]
    assert script.case_metadata is not None
    assert script.case_metadata.case_id == "tc_pref"


def test_registry_updates_multiple_case_metadata_items():
    script = _make_multi_case_script()
    populate_case_metadata(script, session_id=7)
    registry = RuntimeTestCaseRegistry()

    registry.register_script(script, session_id=7)

    assert registry.cases["tc_pref"].trigger_session_id == 7
    assert registry.cases["tc_avoid"].trigger_session_id == 7
    assert [item.case_id for item in script.case_metadata_items] == ["tc_pref", "tc_avoid"]


def test_scorer_builds_multiple_scoreable_cases_from_case_reviews():
    script = _make_multi_case_script()
    populate_case_metadata(script, session_id=5)
    scorer = MileTalkScorer()

    review_result = {
        "case_reviews": [
            {
                "case_id": "tc_pref",
                "reviews": [],
                "session_summary": {
                    "answer_accuracy_score": "correct",
                    "action_correctness_score": "not_applicable",
                    "proactivity_score": "not_applicable",
                },
            },
            {
                "case_id": "tc_avoid",
                "reviews": [],
                "session_summary": {
                    "answer_accuracy_score": "incorrect",
                    "action_correctness_score": "not_applicable",
                    "proactivity_score": "not_applicable",
                },
            },
        ]
    }

    cases = scorer.build_scoreable_cases(session_id=5, script=script, review_result=review_result)

    assert [case.case_id for case in cases] == ["tc_pref", "tc_avoid"]
    scores = scorer.score_session_cases(session_id=5, script=script, review_result=review_result)
    assert [score.case_id for score in scores] == ["tc_pref", "tc_avoid"]


def test_reviewer_returns_case_reviews_for_multiple_primary_bindings(monkeypatch):
    script = _make_multi_case_script()
    session = Session(
        id=9,
        started_at=datetime(2026, 1, 1, 8, 0, 0),
        script=script,
        turns=[
            Turn(id=1, speaker="user", text="按我的习惯来", stage_description="preference: 称呼偏好"),
            Turn(id=2, speaker="assistant", text="好的", stage_description="preference: 称呼偏好"),
        ],
    )
    conversation = Conversation(id=1, sessions=[session])
    user_profile = UserProfile(
        name="测试用户",
        gender="男",
        home_address="家",
    )

    payloads = []

    def _fake_invoke(payload, callbacks=None):
        payloads.append(payload)
        return {
            "reviews": [],
            "session_summary": {
                "total_turns_reviewed": len(payload["answer_turns"]),
                "answer_accuracy_score": "correct",
                "action_correctness_score": "not_applicable",
                "proactivity_score": "not_applicable",
            },
        }

    monkeypatch.setattr(reviewer, "_invoke_chain", _fake_invoke)

    result = reviewer.review(
        session=session,
        conversation=conversation,
        user_profile=user_profile,
        navigation_records=[],
        available_tools=[],
        answer_store=None,
        compiled_specs=None,
    )

    assert len(payloads) == 2
    assert [item["case_id"] for item in result["case_reviews"]] == ["tc_pref", "tc_avoid"]
