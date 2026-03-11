"""
WorkloadBundle round-trip 测试。
"""
import json
import tempfile
from pathlib import Path

import pytest

from miletalk.evaluation.workload import (
    WorkloadBundle,
    WorkloadScriptEntry,
    WorkloadConfig,
    WorkloadMetadata,
    NavigationFact,
    SessionWorldFixtures,
    WorldFixtureEntry,
    WORKLOAD_FORMAT_VERSION,
)


@pytest.fixture
def sample_bundle() -> WorkloadBundle:
    return WorkloadBundle(
        metadata=WorkloadMetadata(description="test workload", seed=42),
        user_profile={"name": "张三", "gender": "男", "age": 30, "city": "杭州",
                       "home_address": "某路1号"},
        scripts=[
            WorkloadScriptEntry(
                session_id=1,
                script_json={
                    "schedule": {
                        "schedule_type": "standard",
                        "scenario": {"id": "s1", "name": "日常通勤", "interval": 30},
                    },
                    "topics": ["t1", "t2"],
                    "stages": [{"description": "出发"}],
                },
            ),
            WorkloadScriptEntry(
                session_id=2,
                script_json={
                    "schedule": {
                        "schedule_type": "avoidance",
                        "scenario": {"id": "s2", "name": "回避测试", "interval": 30},
                        "false_memory_description": "不存在的记忆",
                        "false_memory_category": "schedule",
                    },
                    "topics": [],
                    "stages": [{"description": "测试"}],
                },
            ),
        ],
        navigation_facts=[
            NavigationFact(destination="健身房", timestamp="2026-03-10T18:00:00"),
        ],
        world_fixtures=[
            SessionWorldFixtures(
                session_id=1,
                fixtures=[
                    WorldFixtureEntry(tool_name="get_weather", tool_args={"city": "杭州"}, result={"temp": 15}),
                ],
            ),
        ],
        answers={"schedules": [{"pre_schedule_id": "x"}], "preferences": []},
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
        assert len(loaded.world_fixtures) == 1
        assert loaded.world_fixtures[0].fixtures[0].tool_name == "get_weather"
        assert loaded.answers["schedules"][0]["pre_schedule_id"] == "x"

    def test_json_is_valid(self, sample_bundle: WorkloadBundle, tmp_path: Path):
        path = tmp_path / "workload.json"
        sample_bundle.save(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "metadata" in data
        assert "scripts" in data
        assert "answers" in data


class TestToScript:
    def test_standard_script(self, sample_bundle: WorkloadBundle):
        script = sample_bundle.scripts[0].to_script()
        assert script.schedule.schedule_type.value == "standard"
        assert len(script.topics) == 2

    def test_avoidance_script(self, sample_bundle: WorkloadBundle):
        script = sample_bundle.scripts[1].to_script()
        assert script.schedule.schedule_type.value == "avoidance"
        assert hasattr(script.schedule, "false_memory_description")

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


class TestFromPipeline:
    def test_factory(self):
        bundle = WorkloadBundle.from_pipeline(
            user_profile={"name": "test"},
            scripts_by_session={
                1: {"schedule": {"schedule_type": "standard", "scenario": {"id": "s", "name": "n", "interval": 1}}, "topics": [], "stages": []},
            },
            config={"number_of_groups": 5, "memory_ratio": 0.3, "extra_key": "ignored"},
            description="factory test",
        )
        assert len(bundle.scripts) == 1
        assert bundle.metadata.config.number_of_groups == 5
        assert bundle.metadata.description == "factory test"
