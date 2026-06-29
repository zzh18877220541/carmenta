import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.presentation.workload_report import cli_summary, generate_workload_html


def _bundle_data():
    return {
        "metadata": {
            "format_version": "2.0",
            "created_at": "2026-03-11T18:00:00",
            "description": "test workload",
            "config": {"number_of_groups": 1},
        },
        "user_profile": {"name": "张三", "gender": "男", "age": 30, "city": "杭州", "car_model": "Model Y"},
        "scripts": [
            {
                "session_id": 1,
                "script_json": {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_commute", "name": "通勤", "interval": 30},
                    },
                    "topics": ["pref_recall_coffee"],
                    "stages": [{"description": "preference: 按习惯推荐咖啡"}],
                    "case_metadata": {"primary_capability": "C1"},
                },
            }
        ],
        "navigation_facts": [
            {"destination": "健身房", "timestamp": "2024-06-15T10:00:00", "metadata": {"session_id": 1}}
        ],
        "world_fixtures": [],
        "test_chains": [
            {
                "test_id": "pref-recall-test-1",
                "case_type": "preference_recall",
                "nodes": [
                    {
                        "session_id": 1,
                        "topic_id": "pref_setup_coffee",
                        "stage": "recall",
                        "answer_spec_id": "pref-recall-test-1:preference:recall",
                    }
                ],
            }
        ],
        "answer_specs": [
            {
                "answer_spec_id": "pref-recall-test-1:preference:recall",
                "kind": "preference",
                "test_id": "pref-recall-test-1",
                "topic_id": "pref_setup_coffee",
                "lifecycle_stage": "recall",
                "canonical_value": "只喝冰美式",
                "render_hints": [],
            }
        ],
    }


def _template_bundle_data():
    return {
        "metadata": {
            "format_version": "2.0",
            "created_at": "2026-03-11T18:00:00",
            "description": "template workload",
            "config": {"day_count": 10, "schedule_layout": "weekday-template"},
        },
        "user_profile": {"name": "张三", "gender": "男", "age": 30, "city": "杭州", "car_model": "Model Y"},
        "scripts": [
            {
                "session_id": 1,
                "script_json": {
                    "schedule": {
                        "schedule_type": "pre",
                        "gap_days": 2,
                        "scenario": {"id": "scene_search_nearby_food", "name": "附近美食搜索", "interval": 25},
                        "template_context": {
                            "layout": "weekday_template",
                            "day_index": 1,
                            "calendar_date": "2024-06-17",
                            "day_type": "workday",
                            "slot_tag": "workday_optional_day",
                            "time_bucket": "day",
                        },
                    },
                    "topics": ["schedule_setup"],
                    "stages": [{"description": "schedule_setup: 记录日程"}],
                    "case_metadata": {"primary_capability": "C1"},
                },
            },
            {
                "session_id": 2,
                "script_json": {
                    "schedule": {
                        "schedule_type": "memory",
                        "scenario": {"id": "scene_hospital_visit", "name": "医院就诊", "interval": 40},
                        "template_context": {
                            "layout": "weekday_template",
                            "day_index": 3,
                            "calendar_date": "2024-06-19",
                            "day_type": "workday",
                            "slot_tag": "workday_optional_day",
                            "time_bucket": "day",
                        },
                    },
                    "topics": ["schedule_recall"],
                    "stages": [{"description": "schedule_recall: 唤醒面壁同学"}],
                    "case_metadata": {"primary_capability": "C1"},
                },
            },
            {
                "session_id": 3,
                "script_json": {
                    "schedule": {
                        "schedule_type": "navigation",
                        "scenario": {
                            "id": "scene_navigation_recall",
                            "name": "导航记忆回溯",
                            "interval": 30,
                            "min_days_before": 7,
                        },
                        "template_context": {
                            "layout": "weekday_template",
                            "day_index": 8,
                            "calendar_date": "2024-06-24",
                            "day_type": "workday",
                            "slot_tag": "workday_commute_return",
                            "time_bucket": "evening",
                        },
                    },
                    "topics": ["navigation_recall"],
                    "stages": [{"description": "navigation_recall: 回忆导航"}],
                    "case_metadata": {"primary_capability": "C2"},
                },
            },
        ],
        "navigation_facts": [],
        "world_fixtures": [],
        "test_chains": [
            {
                "test_id": "schedule-recall-1",
                "case_type": "schedule_recall",
                "nodes": [
                    {
                        "session_id": 1,
                        "topic_id": "hospital_appointment",
                        "stage": "setup",
                    },
                    {
                        "session_id": 2,
                        "topic_id": "hospital_appointment",
                        "stage": "recall",
                    },
                ],
            },
            {
                "test_id": "nav-recall-1",
                "case_type": "navigation_recall",
                "nodes": [
                    {
                        "session_id": 3,
                        "topic_id": "nav_topic:nav-recall-1",
                        "stage": "recall",
                    }
                ],
            },
        ],
        "answer_specs": [
            {
                "answer_spec_id": "schedule-recall-1:schedule:recall",
                "kind": "schedule",
                "test_id": "schedule-recall-1",
                "event_description": "医院就诊",
                "event_time": "2024-06-19T13:00:00",
                "canonical_slots": {"location": "市人民医院"},
            },
            {
                "answer_spec_id": "nav-recall-1:navigation:recall",
                "kind": "navigation",
                "test_id": "nav-recall-1",
                "destination": "某地点",
                "user_time_expression": "上周一",
                "correct": True,
            },
        ],
    }


def _reasoning_preview_bundle_data():
    return {
        "metadata": {
            "format_version": "2.0",
            "created_at": "2026-03-25T10:00:00",
            "description": "reasoning preview workload",
            "config": {"number_of_groups": 1},
        },
        "user_profile": {"name": "张三"},
        "scripts": [
            {
                "session_id": 1,
                "script_json": {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_a", "name": "闲聊A", "interval": 30},
                    }
                },
            },
            {
                "session_id": 2,
                "script_json": {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_b", "name": "闲聊B", "interval": 30},
                    }
                },
            },
            {
                "session_id": 3,
                "script_json": {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_c", "name": "总结偏好", "interval": 30},
                    }
                },
            },
        ],
        "navigation_facts": [],
        "world_fixtures": [],
        "test_chains": [
            {
                "test_id": "reasoning-001",
                "case_type": "reasoning",
                "nodes": [
                    {
                        "session_id": 1,
                        "topic_id": "reasoning_film_tv_anime_sao",
                        "stage": "setup",
                        "answer_spec_id": "reasoning-001:preference:setup:reasoning_film_tv_anime_sao",
                    },
                    {
                        "session_id": 2,
                        "topic_id": "reasoning_film_tv_anime_jojo",
                        "stage": "setup",
                        "answer_spec_id": "reasoning-001:preference:setup:reasoning_film_tv_anime_jojo",
                    },
                    {
                        "session_id": 3,
                        "topic_id": "reasoning_topic:reasoning-001",
                        "stage": "recall",
                        "answer_spec_id": "reasoning-001:reasoning:recall",
                    },
                ],
            }
        ],
        "answer_specs": [
            {
                "answer_spec_id": "reasoning-001:preference:setup:reasoning_film_tv_anime_sao",
                "kind": "preference",
                "test_id": "reasoning-001",
                "topic_id": "reasoning_film_tv_anime_sao",
                "lifecycle_stage": "setup",
                "canonical_value": "我很喜欢刀剑神域",
                "render_hints": [],
            },
            {
                "answer_spec_id": "reasoning-001:preference:setup:reasoning_film_tv_anime_jojo",
                "kind": "preference",
                "test_id": "reasoning-001",
                "topic_id": "reasoning_film_tv_anime_jojo",
                "lifecycle_stage": "setup",
                "canonical_value": "我很喜欢JOJO",
                "render_hints": [],
            },
            {
                "answer_spec_id": "reasoning-001:reasoning:recall",
                "kind": "reasoning",
                "test_id": "reasoning-001",
                "domain_id": "film_tv",
                "domain_name": "影视",
                "label_id": "anime",
                "label_name": "日漫",
                "evidence_ids": ["reasoning_film_tv_anime_sao", "reasoning_film_tv_anime_jojo"],
                "evidence_spec_ids": [
                    "reasoning-001:preference:setup:reasoning_film_tv_anime_sao",
                    "reasoning-001:preference:setup:reasoning_film_tv_anime_jojo",
                ],
                "selected_topic_ids": ["reasoning_film_tv_anime_sao", "reasoning_film_tv_anime_jojo"],
                "reasoning_group": "film_tv",
                "expected_super_category": "日漫",
            },
        ],
    }


def _preference_recall_preview_bundle_data():
    return {
        "metadata": {
            "format_version": "2.0",
            "created_at": "2026-03-25T10:05:00",
            "description": "preference recall preview workload",
            "config": {"number_of_groups": 1},
        },
        "user_profile": {"name": "张三"},
        "scripts": [
            {
                "session_id": 1,
                "script_json": {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_setup", "name": "建立偏好", "interval": 30},
                    }
                },
            },
            {
                "session_id": 2,
                "script_json": {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "scene_recall", "name": "回忆偏好", "interval": 30},
                    }
                },
            },
        ],
        "navigation_facts": [],
        "world_fixtures": [],
        "test_chains": [
            {
                "test_id": "pref-chain-001",
                "case_type": "preference_recall",
                "nodes": [
                    {
                        "session_id": 1,
                        "topic_id": "pref_setup_coffee",
                        "stage": "setup",
                        "answer_spec_id": "pref-chain-001:preference:setup",
                    },
                    {
                        "session_id": 2,
                        "topic_id": "pref_recall_coffee",
                        "stage": "recall",
                        "answer_spec_id": "pref-chain-001:preference:recall",
                    },
                ],
            }
        ],
        "answer_specs": [
            {
                "answer_spec_id": "pref-chain-001:preference:setup",
                "kind": "preference",
                "test_id": "pref-chain-001",
                "topic_id": "pref_setup_coffee",
                "lifecycle_stage": "setup",
                "canonical_value": "更喜欢拿铁",
                "render_hints": [],
            },
            {
                "answer_spec_id": "pref-chain-001:preference:recall",
                "kind": "preference",
                "test_id": "pref-chain-001",
                "topic_id": "pref_setup_coffee",
                "lifecycle_stage": "recall",
                "canonical_value": "只喝冰美式",
                "render_hints": [],
            },
        ],
    }


def test_generate_workload_html_includes_test_case_count():
    html = generate_workload_html(_bundle_data(), source_path="workload.json")

    assert "Test Chains" in html
    assert "pref-recall-test-1" in html


def test_generate_workload_html_includes_answer_specs():
    html = generate_workload_html(_bundle_data(), source_path="workload.json")
    assert "Answer Specs" in html
    assert "preference" in html


def test_generate_workload_html_includes_canonical_nav_facts():
    html = generate_workload_html(_bundle_data(), source_path="workload.json")
    assert "Canonical Nav Facts" in html or "导航事实" in html


def test_cli_summary_includes_test_case_count(capsys):
    cli_summary(_bundle_data(), "workload.json")
    out = capsys.readouterr().out

    assert "Test Chains" in out
    assert "1" in out


def test_cli_summary_includes_answer_specs_count(capsys):
    cli_summary(_bundle_data(), "workload.json")
    out = capsys.readouterr().out
    assert "Answer Specs" in out


def test_cli_summary_prefers_reasoning_chain_spec(capsys):
    cli_summary(_reasoning_preview_bundle_data(), "workload.json")
    out = capsys.readouterr().out

    assert "影视: 「日漫」 | 线索: 我很喜欢刀剑神域" in out
    assert "我很喜欢JOJO" in out


def test_cli_summary_prefers_trigger_spec_over_first_setup_spec(capsys):
    cli_summary(_preference_recall_preview_bundle_data(), "workload.json")
    out = capsys.readouterr().out

    assert "[recall] pref_setup_coffee: 只喝冰美式" in out


def test_generate_workload_html_includes_template_day_sections():
    html = generate_workload_html(_template_bundle_data(), source_path="workload.json")

    assert "模板调度视图" in html
    assert "跨天关系" in html
    assert "D01 / Workday / 白天可选" in html
    assert "最小回溯天数" in html


def test_cli_summary_includes_template_day_statistics(capsys):
    cli_summary(_template_bundle_data(), "workload.json")
    out = capsys.readouterr().out

    assert "Days" in out
    assert "Workdays" in out
    assert "模板调度分布" in out
    assert "D01" in out
    assert "白天可选" in out
