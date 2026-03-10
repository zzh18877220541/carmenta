from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.utils.checkpoint import PipelineState


def test_pipeline_state_round_trip_preserves_topic_manager_states():
    state = PipelineState(
        sessions_completed=2,
        preference_manager_state={
            "unlocked": {"pref_setup_coffee": True},
            "assigned": ["pref_setup_coffee"],
            "recalled": ["pref_setup_coffee"],
            "updated": [],
        },
        procedural_manager_state={
            "unlocked": {"proc_setup_evening": True},
            "assigned": [],
            "recalled": ["proc_setup_evening"],
            "updated": ["proc_setup_evening"],
        },
    )

    restored = PipelineState.from_dict(state.to_dict())

    assert restored.preference_manager_state["assigned"] == ["pref_setup_coffee"]
    assert restored.procedural_manager_state["updated"] == ["proc_setup_evening"]


def test_pipeline_state_from_legacy_dict_defaults_topic_manager_states():
    restored = PipelineState.from_dict({"sessions_completed": 1})

    assert restored.sessions_completed == 1
    assert restored.preference_manager_state == {}
    assert restored.procedural_manager_state == {}
