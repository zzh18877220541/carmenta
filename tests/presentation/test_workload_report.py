from miletalk.presentation.workload_report import cli_summary, generate_workload_html


def _bundle_data():
    return {
        "metadata": {
            "format_version": "1.0",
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
        "answers": {"preferences": []},
        "navigation_facts": [
            {"destination": "健身房", "timestamp": "2024-06-15T10:00:00", "metadata": {"session_id": 1}}
        ],
        "world_fixtures": [],
        "test_cases": [
            {
                "test_id": "pref-recall-test-1",
                "primary_case_type": "preference_recall",
                "trigger_session_id": 1,
                "supporting_session_ids": [],
                "topic_refs": ["pref_setup_coffee"],
                "secondary_payloads": [],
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


def test_generate_workload_html_includes_test_case_count():
    html = generate_workload_html(_bundle_data(), source_path="workload.json")

    assert "Test Cases" in html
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

    assert "Test Cases" in out
    assert "1" in out


def test_cli_summary_includes_answer_specs_count(capsys):
    cli_summary(_bundle_data(), "workload.json")
    out = capsys.readouterr().out
    assert "Answer Specs" in out
