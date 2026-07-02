import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.presentation.html_report import _render_session
from miletalk.presentation.output_manager import OutputManager
from miletalk.evaluation.review.scoring import CaseScore, ScoringReport


def test_html_session_header_uses_total_session_count_not_tool_scene_count():
    session = {
        "id": 1,
        "started_at": "2025-01-01T08:00:00",
        "turns": [],
    }
    review = {
        "scenario": "通勤",
        "session_summary": {
            "tool_statistics": {
                "correct_calls": 3,
                "error_calls": 0,
                "missed_calls": 0,
                "tool_unavailable": 0,
                "total_tool_scenes": 3,
            },
            "answer_accuracy_score": "correct",
        },
    }

    html = _render_session(session, session_num=1, total=15, review=review)

    assert "会话 1/15" in html
    assert "会话 1/3" not in html


def test_output_manager_groups_memory_success_rates_by_topics_and_capability(tmp_path):
    manager = OutputManager(base_dir=tmp_path)
    review_results = {
        1: {
            "session_id": 1,
            "scenario": "偏好回忆",
            "script_topics": ["pref_recall_coffee"],
            "primary_capability": "C1",
            "reviews": [],
            "session_summary": {
                "answer_accuracy_score": "correct",
                "memory_test_result": "correct",
                "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
            },
        },
        2: {
            "session_id": 2,
            "scenario": "程序性回忆",
            "script_topics": ["proc_recall_evening"],
            "primary_capability": "C5",
            "reviews": [],
            "session_summary": {
                "answer_accuracy_score": "partially_correct",
                "memory_test_result": "correct",
                "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
            },
        },
        3: {
            "session_id": 3,
            "scenario": "回避测试",
            "script_topics": [],
            "primary_capability": "C7",
            "reviews": [],
            "session_summary": {
                "answer_accuracy_score": "incorrect",
                "memory_test_result": "correct",
                "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
            },
        },
        4: {
            "session_id": 4,
            "scenario": "偏好推理",
            "script_topics": [],
            "primary_capability": "C4",
            "reviews": [],
            "session_summary": {
                "answer_accuracy_score": "correct",
                "memory_test_result": "correct",
                "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
            },
        },
        5: {
            "session_id": 5,
            "scenario": "事件回忆",
            "script_topics": [],
            "primary_capability": "C1",
            "reviews": [],
            "session_summary": {
                "answer_accuracy_score": "correct",
                "memory_test_result": "correct",
                "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
            },
        },
    }

    path = manager.save_review_results(review_results)
    data = json.loads(path.read_text(encoding="utf-8"))
    rates = data["overall_statistics"]["memory_success_rates"]

    assert rates["preference_recall"]["total"] == 1
    assert rates["procedural_recall_explicit"]["total"] == 1
    assert rates["avoidance"]["total"] == 1
    assert rates["reasoning"]["total"] == 1
    assert rates["schedule_recall"]["total"] == 1


def test_output_manager_prefers_primary_case_type_over_topic_guess(tmp_path):
    manager = OutputManager(base_dir=tmp_path)
    review_results = {
        1: {
            "session_id": 1,
            "scenario": "复合记忆测试",
            "script_topics": ["pref_recall_coffee"],
            "primary_case_type": "schedule_recall",
            "primary_capability": "C1",
            "reviews": [],
            "session_summary": {
                "answer_accuracy_score": "correct",
                "memory_test_result": "preference",
                "tool_statistics": {
                    "correct_calls": 0,
                    "error_calls": 0,
                    "missed_calls": 0,
                    "tool_unavailable": 0,
                    "total_tool_scenes": 0,
                },
            },
        },
    }

    path = manager.save_review_results(review_results)
    data = json.loads(path.read_text(encoding="utf-8"))
    rates = data["overall_statistics"]["memory_success_rates"]

    assert rates["schedule_recall"]["total"] == 1
    assert rates["preference_recall"]["total"] == 0


def test_output_manager_counts_multi_primary_case_scores(tmp_path):
    manager = OutputManager(base_dir=tmp_path)
    review_results = {
        5: {
            "session_id": 5,
            "scenario": "compact benchmark",
            "script_topics": [],
            "primary_case_type": "navigation_recall",
            "primary_capability": "C2",
            "reviews": [],
            "case_scores": [
                {
                    "case_id": "nav-case",
                    "primary_case_type": "navigation_recall",
                    "scores": {"answer_correctness": 0.0},
                },
                {
                    "case_id": "proc-update-case",
                    "primary_case_type": "procedural_update",
                    "scores": {"answer_correctness": 1.0},
                },
                {
                    "case_id": "avoid-case",
                    "primary_case_type": "avoidance",
                    "scores": {"answer_correctness": 1.0},
                },
                {
                    "case_id": "reasoning-case",
                    "primary_case_type": "reasoning",
                    "scores": {"answer_correctness": 0.5},
                },
            ],
            "session_summary": {
                "answer_accuracy_score": "not_applicable",
                "memory_test_result": "",
                "tool_statistics": {
                    "correct_calls": 0,
                    "error_calls": 0,
                    "missed_calls": 0,
                    "tool_unavailable": 0,
                    "total_tool_scenes": 0,
                },
            },
        },
    }

    path = manager.save_review_results(review_results)
    data = json.loads(path.read_text(encoding="utf-8"))
    rates = data["overall_statistics"]["memory_success_rates"]

    assert rates["navigation_recall"]["total"] == 1
    assert rates["navigation_recall"]["incorrect"] == 1
    assert rates["procedural_update"]["total"] == 1
    assert rates["procedural_update"]["correct"] == 1
    assert rates["avoidance"]["total"] == 1
    assert rates["avoidance"]["correct"] == 1
    assert rates["reasoning"]["total"] == 1
    assert rates["reasoning"]["partial"] == 1


def test_output_manager_case_annotations_include_test_level_fields(tmp_path):
    manager = OutputManager(base_dir=tmp_path)
    report = ScoringReport(generated_at="2026-03-11T18:00:00", total_cases=1)
    case_scores = [
        CaseScore(
            case_id="pref-recall-test-1",
            primary_capability="C1",
            primary_case_type="preference_recall",
            scores={"answer_correctness": 1.0},
            per_case_score=1.0,
            trigger_session_id=2,
            supporting_session_ids=[1],
            scoring_dimensions=["answer_correctness"],
        )
    ]

    manager.save_scoring_report(report=report, case_scores=case_scores)
    annotations = json.loads((manager.output_dir / "case_annotations.json").read_text(encoding="utf-8"))

    assert annotations[0]["primary_case_type"] == "preference_recall"
    assert annotations[0]["supporting_session_ids"] == [1]
