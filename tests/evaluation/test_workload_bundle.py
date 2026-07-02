"""WorkloadBundle V2 契约与 round-trip 测试。"""
import json
from pathlib import Path

import pytest

from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode
from miletalk.evaluation.cases.answer_specs import PreferenceAnswerSpec
from miletalk.evaluation.workload import (
    NavigationFact,
    WORKLOAD_FORMAT_VERSION,
    WorkloadBundle,
    WorkloadMetadata,
    WorkloadScriptEntry,
)


@pytest.fixture
def sample_chain() -> TestChain:
    return TestChain(
        test_id="tc_pref_1",
        case_type=TestCaseType.PREFERENCE_RECALL,
        nodes=[
            TestNode(
                session_id=1,
                topic_id="pref_setup_user_nickname",
                stage="recall",
                answer_spec_id="tc_pref_1:preference",
            )
        ],
    )


@pytest.fixture
def sample_bundle(sample_chain: TestChain) -> WorkloadBundle:
    return WorkloadBundle(
        metadata=WorkloadMetadata(description="test workload", seed=42),
        user_profile={
            "name": "张三",
            "gender": "男",
            "age": 30,
            "city": "杭州",
            "home_address": "某路1号",
        },
        scripts=[
            WorkloadScriptEntry(
                session_id=1,
                script_json={
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "s1", "name": "日常通勤", "interval": 30},
                    },
                    "topics": [
                        {
                            "id": "pref_setup_user_nickname",
                            "topic_type": "preference",
                            "name": "称呼偏好",
                            "description": "记录称呼偏好",
                        }
                    ],
                    "stages": [{"description": "preference_recall: 你喜欢我怎么称呼你"}],
                },
            ),
            WorkloadScriptEntry(
                session_id=2,
                script_json={
                    "schedule": {
                        "schedule_type": "navigation",
                        "scenario": {"id": "scene_navigation_recall", "name": "导航回忆", "interval": 30},
                        "user_time_expression": "前天",
                        "pre_link_number": 2,
                        "correct": False,
                        "destination": "浦东机场",
                        "actual_time_expression": "上周五",
                        "actual_date": "2024-06-14T10:00:00",
                        "is_ready": True,
                    },
                    "topics": [],
                    "stages": [{"description": "navigation_recall: 你前天是不是导航去过浦东机场"}],
                },
            ),
        ],
        navigation_facts=[
            NavigationFact(destination="健身房", timestamp="2026-03-10T18:00:00"),
        ],
        test_chains=[sample_chain],
        answer_specs=[
            {
                "answer_spec_id": "tc_pref_1:preference",
                "kind": "preference",
                "test_id": "tc_pref_1",
                "topic_id": "pref_setup_user_nickname",
                "lifecycle_stage": "recall",
                "canonical_value": "叫我老王",
                "render_hints": [],
            }
        ],
    )


class TestRoundTrip:
    def test_save_and_load(self, sample_bundle: WorkloadBundle, tmp_path: Path):
        path = tmp_path / "workload.json"
        sample_bundle.save(path)
        loaded = WorkloadBundle.load(path)

        assert loaded.metadata.description == "test workload"
        assert loaded.metadata.seed == 42
        assert loaded.metadata.format_version == WORKLOAD_FORMAT_VERSION
        assert loaded.user_profile["name"] == "张三"
        assert len(loaded.scripts) == 2
        assert loaded.scripts[0].session_id == 1
        assert loaded.scripts[1].session_id == 2
        assert len(loaded.navigation_facts) == 1
        assert loaded.navigation_facts[0].destination == "健身房"
        assert len(loaded.test_chains) == 1
        assert loaded.test_chains[0].test_id == "tc_pref_1"
        assert loaded.answer_specs[0]["kind"] == "preference"

    def test_json_is_valid(self, sample_bundle: WorkloadBundle, tmp_path: Path):
        path = tmp_path / "workload.json"
        sample_bundle.save(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "metadata" in data
        assert "scripts" in data
        assert "test_chains" in data
        assert "answer_specs" in data
        assert "world_fixtures" not in data
        assert "answers" not in data
        assert "test_cases" not in data

    def test_save_and_load_preserves_test_chains(self, sample_bundle: WorkloadBundle, tmp_path: Path):
        path = tmp_path / "workload.json"
        sample_bundle.save(path)
        loaded = WorkloadBundle.load(path)

        assert len(loaded.test_chains) == 1
        assert loaded.test_chains[0].nodes[0].topic_id == "pref_setup_user_nickname"
        assert loaded.test_chains[0].nodes[0].answer_spec_id == "tc_pref_1:preference"


class TestToScript:
    def test_standard_script(self, sample_bundle: WorkloadBundle):
        script = sample_bundle.scripts[0].to_script()
        assert script.schedule.schedule_type.value == "standard"
        assert len(script.topics) == 1

    def test_navigation_script(self, sample_bundle: WorkloadBundle):
        script = sample_bundle.scripts[1].to_script()
        assert script.schedule.schedule_type.value == "navigation"
        assert script.schedule.destination == "浦东机场"

    def test_unknown_schedule_type_raises(self):
        entry = WorkloadScriptEntry(
            session_id=99,
            script_json={
                "schedule": {"schedule_type": "unknown", "scenario": {"id": "x", "name": "x", "interval": 1}},
                "topics": [],
                "stages": [],
            },
        )
        with pytest.raises(ValueError, match="Unknown schedule_type"):
            entry.to_script()

    def test_legacy_schedule_type_raises(self):
        entry = WorkloadScriptEntry(
            session_id=2,
            script_json={
                "schedule": {
                    "schedule_type": "avoidance",
                    "scenario": {"id": "s2", "name": "回避测试", "interval": 30},
                },
                "topics": [],
                "stages": [{"description": "测试"}],
            },
        )
        with pytest.raises(ValueError, match="Legacy schedule_type"):
            entry.to_script()

    def test_script_round_trip_rejects_embedded_bindings(self):
        entry = WorkloadScriptEntry(
            session_id=1,
            script_json={
                "schedule": {
                    "schedule_type": "standard",
                    "scenario": {"id": "s1", "name": "日常通勤", "interval": 30},
                },
                "topics": [],
                "stages": [{"description": "出发"}],
                "test_bindings": [{"test_id": "legacy"}],
            },
        )

        with pytest.raises(ValueError, match="Legacy script fields"):
            entry.to_script()

    def test_script_round_trip_rejects_legacy_schedule_fields(self):
        entry = WorkloadScriptEntry(
            session_id=3,
            script_json={
                "schedule": {
                    "schedule_type": "standard",
                    "scenario": {"id": "s3", "name": "标准会话", "interval": 30},
                    "false_memory_description": "不存在的记忆",
                },
                "topics": [],
                "stages": [{"description": "测试"}],
            },
        )

        with pytest.raises(ValueError, match="Legacy schedule fields"):
            entry.to_script()


class TestLoad:
    def test_load_rejects_legacy_format_version(self, tmp_path: Path):
        path = tmp_path / "workload.json"
        payload = {
            "metadata": {"format_version": "1.0"},
            "user_profile": {},
            "scripts": [],
            "navigation_facts": [],
            "world_fixtures": [],
            "test_chains": [],
            "answer_specs": [],
        }
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

        with pytest.raises(ValueError, match="Unsupported workload format version"):
            WorkloadBundle.load(path)

    def test_load_rejects_legacy_top_level_fields(self, tmp_path: Path):
        path = tmp_path / "workload.json"
        payload = {
            "metadata": {"format_version": WORKLOAD_FORMAT_VERSION},
            "user_profile": {},
            "scripts": [],
            "navigation_facts": [],
            "world_fixtures": [],
            "test_chains": [],
            "answer_specs": [],
            "answers": {},
        }
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

        with pytest.raises(ValueError, match="Legacy workload fields"):
            WorkloadBundle.load(path)

    def test_load_rejects_world_fixtures_field(self, tmp_path: Path):
        path = tmp_path / "workload.json"
        payload = {
            "metadata": {"format_version": WORKLOAD_FORMAT_VERSION},
            "user_profile": {},
            "scripts": [],
            "navigation_facts": [],
            "world_fixtures": [],
            "test_chains": [],
            "answer_specs": [],
        }
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

        with pytest.raises(ValueError, match="world_fixtures"):
            WorkloadBundle.load(path)


class TestFromPipeline:
    def test_factory(self, sample_chain: TestChain):
        bundle = WorkloadBundle.from_pipeline(
            user_profile={"name": "test"},
            scripts_by_session={
                1: {
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "s", "name": "n", "interval": 1},
                    },
                    "topics": [],
                    "stages": [],
                },
            },
            config={"number_of_groups": 5, "memory_ratio": 0.3, "extra_key": "ignored"},
            answers={"legacy": ["ignored"]},
            test_cases=[{"legacy": "ignored"}],
            test_chains=[sample_chain],
            answer_specs=[
                PreferenceAnswerSpec(
                    answer_spec_id="tc_pref_1:preference",
                    test_id="tc_pref_1",
                    topic_id="pref_setup_user_nickname",
                    lifecycle_stage="recall",
                    canonical_value="叫我老王",
                )
            ],
            description="factory test",
        )
        payload = bundle.model_dump(mode="json")

        assert len(bundle.scripts) == 1
        assert bundle.metadata.config.number_of_groups == 5
        assert bundle.metadata.description == "factory test"
        assert len(bundle.test_chains) == 1
        assert bundle.answer_specs[0]["kind"] == "preference"
        assert "world_fixtures" not in payload
        assert "answers" not in payload
        assert "test_cases" not in payload
