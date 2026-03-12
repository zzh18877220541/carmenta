from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.utils.checkpoint import CheckpointManager, snapshot_pipeline_state
from miletalk.evaluation.testchain.models import TestCaseDefinition


class DummyModel:
    def __init__(self, data):
        self._data = data

    def model_dump(self, mode="json", serialize_as_any=False):
        return dict(self._data)


class DummyMemoryStore:
    def __init__(self):
        self._memories = {
            "mem-1": DummyModel({"id": "mem-1", "content": "记忆"}),
        }


class DummyNavigationStore:
    def __init__(self):
        self._records = {
            "nav-1": DummyModel({"id": "nav-1", "destination": "公司"}),
        }


def test_snapshot_pipeline_state_preserves_current_resume_position():
    state = snapshot_pipeline_state(
        user_profile=DummyModel({"name": "张伟"}),
        conversation=DummyModel({"sessions": []}),
        memory_tools=DummyMemoryStore(),
        navigation_tools=DummyNavigationStore(),
        sessions_completed=2,
        total_groups=10,
        groups_started=3,
        config={"mode": "test"},
        answers={"preferences": []},
        preference_manager_state={"assigned": ["pref_setup_coffee"]},
        procedural_manager_state={"assigned": ["proc_setup_evening"]},
        scripts={"2": {"schedule": {"id": "schedule-2"}}},
        memory_snapshots_index={"s2_t3": "snapshots/s2_t3.json"},
        current_session_id=2,
        current_turn_id=3,
        current_script=DummyModel({"schedule": {"id": "schedule-2"}}),
        history_scripts_ready=2,
        canonical_navigation_facts=[
            {"destination": "健身房", "timestamp": "2024-06-15T10:00:00",
             "metadata": {"session_id": 1, "scenario_id": "s1", "source": "canonical"}},
        ],
    )

    assert state.current_session_id == 2
    assert state.current_turn_id == 3
    assert state.current_script == {"schedule": {"id": "schedule-2"}}
    assert state.answers == {"preferences": []}
    assert state.history_scripts_ready == 2
    assert len(state.canonical_navigation_facts) == 1
    assert state.canonical_navigation_facts[0]["destination"] == "健身房"


def test_checkpoint_manager_can_replace_current_state_with_snapshot(tmp_path):
    manager = CheckpointManager(auto_save_interval=1)
    manager.setup_auto_save(tmp_path / "checkpoint.json")

    state = snapshot_pipeline_state(
        user_profile=DummyModel({"name": "张伟"}),
        conversation=DummyModel({"sessions": []}),
        memory_tools=None,
        navigation_tools=None,
        sessions_completed=1,
        total_groups=5,
        groups_started=1,
        config={"source": "snapshot"},
        current_session_id=1,
        current_turn_id=0,
        current_script={"schedule": {"id": "schedule-1"}},
    )

    manager.replace_state(state)
    restored = manager.get_current_state()

    assert restored is not None
    assert restored.config == {"source": "snapshot"}
    assert restored.current_session_id == 1
    assert restored.current_script == {"schedule": {"id": "schedule-1"}}


def test_snapshot_pipeline_state_preserves_test_cases():
    state = snapshot_pipeline_state(
        user_profile=DummyModel({"name": "张伟"}),
        conversation=DummyModel({"sessions": []}),
        memory_tools=None,
        navigation_tools=None,
        sessions_completed=1,
        total_groups=5,
        groups_started=1,
        config={"source": "snapshot"},
        test_cases=[
            TestCaseDefinition(
                test_id="pref-recall-test-1",
                primary_case_type="preference_recall",
                trigger_session_id=2,
                supporting_session_ids=[1],
                topic_refs=["pref_setup_coffee"],
            )
        ],
    )

    assert len(state.test_cases) == 1
    assert state.test_cases[0]["test_id"] == "pref-recall-test-1"
