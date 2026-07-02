from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.data_catalog.registry import SCENARIOS
from miletalk.core.models import PreferenceTopic, ProceduralTopic, TopicType


def test_preference_and_procedural_topics_support_is_updatable_flag():
    pref = PreferenceTopic(
        id="pref_setup_coffee",
        name="咖啡偏好",
        description="建立咖啡偏好",
        category="food",
        answer_kind="text",
        is_updatable=False,
        update_mode="replace",
    )
    proc = ProceduralTopic(
        id="proc_setup_evening",
        name="下班流程",
        description="教授下班流程",
        update_mode="replace",
    )

    assert pref.is_updatable is False
    assert pref.update_mode == "replace"
    assert pref.category == "food"
    assert pref.answer_kind == "text"
    assert pref.topic_type == TopicType.PREFERENCE
    assert proc.is_updatable is True
    assert proc.update_mode == "replace"
    assert proc.topic_type == TopicType.PROCEDURAL


def test_consolidated_topic_type_enum_values():
    assert TopicType.PREFERENCE == "preference"
    assert TopicType.PROCEDURAL == "procedural"
    assert TopicType.SCHEDULE == "schedule"


def test_move_house_shuttle_scenario_removed_from_registry():
    assert all(s.id != "scene_move_house_shuttle" for s in SCENARIOS)
