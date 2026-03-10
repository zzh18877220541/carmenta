from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.resgistry import SCENARIOS
from miletalk.core.models import (
    PreferenceRecallTopic,
    PreferenceTopic,
    PreferenceUpdateTopic,
    PreferenceVerifyTopic,
    ProceduralRecallTopic,
    ProceduralTopic,
    ProceduralUpdateTopic,
    ProceduralVerifyTopic,
    TopicType,
)


def test_preference_and_procedural_topics_support_is_updatable_flag():
    pref = PreferenceTopic(
        id="pref_setup_coffee",
        name="咖啡偏好",
        description="建立咖啡偏好",
        is_updatable=False,
        update_mode="replace",
        linked_update_scenario_ids=["scene_commute_evening"],
        linked_verify_scenario_ids=["scene_search_nearby_food"],
        linked_recall_topic=[
            PreferenceRecallTopic(
                id="pref_recall_coffee",
                name="咖啡偏好回忆",
                description="触发咖啡偏好",
                dependency_id="pref_setup_coffee",
            )
        ],
    )
    proc = ProceduralTopic(
        id="proc_setup_evening",
        name="下班流程",
        description="教授下班流程",
        update_mode="replace",
        linked_update_scenario_ids=["scene_commute_evening"],
        linked_verify_scenario_ids=["scene_commute_evening"],
        linked_recall_topic=[
            ProceduralRecallTopic(
                id="proc_recall_evening",
                name="下班流程回忆",
                description="触发下班流程",
                dependency_id="proc_setup_evening",
            )
        ],
    )

    assert pref.is_updatable is False
    assert pref.update_mode == "replace"
    assert pref.linked_update_scenario_ids == ["scene_commute_evening"]
    assert pref.linked_verify_scenario_ids == ["scene_search_nearby_food"]
    assert proc.is_updatable is True
    assert proc.update_mode == "replace"
    assert proc.linked_update_scenario_ids == ["scene_commute_evening"]
    assert proc.linked_verify_scenario_ids == ["scene_commute_evening"]


def test_update_and_verify_topic_types_exist():
    assert TopicType.PREFERENCE_UPDATE == "preference_update"
    assert TopicType.PREFERENCE_VERIFY == "preference_verify"
    assert TopicType.PROCEDURAL_UPDATE == "procedural_update"
    assert TopicType.PROCEDURAL_VERIFY == "procedural_verify"


def test_preference_update_topic_carries_old_value_summary():
    topic = PreferenceUpdateTopic(
        id="pref_setup_coffee_update",
        name="咖啡偏好（更新）",
        description="用户自然表达新偏好",
        dependency_id="pref_setup_coffee",
        old_value_summary="以前默认拿铁",
    )

    assert topic.topic_type == TopicType.PREFERENCE_UPDATE
    assert topic.old_value_summary == "以前默认拿铁"
    assert topic.dependency_id == "pref_setup_coffee"


def test_procedural_verify_topic_carries_verify_mode():
    topic = ProceduralVerifyTopic(
        id="proc_setup_evening_verify",
        name="下班流程（更新验证）",
        description="验证更新后的流程",
        dependency_id="proc_setup_evening",
        verify_mode="u2",
    )

    assert topic.topic_type == TopicType.PROCEDURAL_VERIFY
    assert topic.verify_mode == "u2"


def test_move_house_shuttle_scenario_removed_from_registry():
    assert all(s.id != "scene_move_house_shuttle" for s in SCENARIOS)
