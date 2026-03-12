from pathlib import Path
import sys
import importlib
import random

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    GeneralTopic,
    PreferenceRecallTopic,
    PreferenceTopic,
    ToolCallTopic,
    ProceduralRecallTopic,
    ProceduralTopic,
)
from miletalk.core.preference_manager import (
    PreferenceTopicManager,
    ProceduralTopicManager,
)
screenwriter_module = importlib.import_module("miletalk.evaluation.agents.screenwriter")


def _build_preference_topic(topic_id: str) -> PreferenceTopic:
    return PreferenceTopic(
        id=topic_id,
        name="咖啡偏好",
        description="建立咖啡偏好",
        linked_update_scenario_ids=["scene_commute_evening"],
        linked_verify_scenario_ids=["scene_search_nearby_food"],
        linked_recall_topic=[
            PreferenceRecallTopic(
                id=f"{topic_id}_recall",
                name="咖啡偏好回忆",
                description="触发咖啡偏好",
                dependency_id=topic_id,
            )
        ],
    )


def _build_procedural_topic(topic_id: str) -> ProceduralTopic:
    return ProceduralTopic(
        id=topic_id,
        name="下班流程",
        description="教授下班流程",
        linked_update_scenario_ids=["scene_commute_evening"],
        linked_verify_scenario_ids=["scene_search_nearby_food"],
        linked_recall_topic=[
            ProceduralRecallTopic(
                id=f"{topic_id}_recall",
                name="下班流程回忆",
                description="触发下班流程",
                dependency_id=topic_id,
            )
        ],
    )


@pytest.mark.parametrize(
    ("manager_factory", "topic_factory", "topic_id"),
    [
        (PreferenceTopicManager, _build_preference_topic, "pref_setup_test"),
        (ProceduralTopicManager, _build_procedural_topic, "proc_setup_test"),
    ],
)
def test_topic_manager_only_exposes_recalled_not_updated_topics(
    manager_factory,
    topic_factory,
    topic_id,
):
    topic = topic_factory(topic_id)
    manager = manager_factory([topic])

    assert manager.get_updatable_topics() == []

    manager.mark_recalled(topic.id)

    assert [candidate.id for candidate in manager.get_updatable_topics()] == [topic.id]

    manager.mark_updated(topic.id)

    assert manager.get_updatable_topics() == []


@pytest.mark.parametrize(
    ("manager_factory", "topic_factory", "topic_id"),
    [
        (PreferenceTopicManager, _build_preference_topic, "pref_setup_reset"),
        (ProceduralTopicManager, _build_procedural_topic, "proc_setup_reset"),
    ],
)
def test_topic_manager_can_clear_assignment_and_reset_runtime_update_state(
    manager_factory,
    topic_factory,
    topic_id,
):
    topic = topic_factory(topic_id)
    manager = manager_factory([topic])

    manager.mark_assigned(topic.id)
    assert manager.is_assigned(topic.id) is True

    manager.clear_assigned(topic.id)
    assert manager.is_assigned(topic.id) is False

    manager.mark_recalled(topic.id)
    manager.mark_updated(topic.id)
    manager.reset()

    assert manager.is_assigned(topic.id) is False
    assert manager.is_unlocked(topic.id) is False
    assert manager.get_updatable_topics() == []


@pytest.mark.parametrize(
    ("manager_factory", "topic_factory", "topic_id"),
    [
        (PreferenceTopicManager, _build_preference_topic, "pref_setup_restore"),
        (ProceduralTopicManager, _build_procedural_topic, "proc_setup_restore"),
    ],
)
def test_topic_manager_can_dump_and_restore_runtime_state(
    manager_factory,
    topic_factory,
    topic_id,
):
    topic = topic_factory(topic_id)
    manager = manager_factory([topic])
    manager.unlock(topic.id)
    manager.mark_assigned(topic.id)
    manager.mark_recalled(topic.id)

    state = manager.get_runtime_state()

    restored = manager_factory([topic_factory(topic_id)])
    restored.restore_runtime_state(state)

    assert restored.is_unlocked(topic.id) is True
    assert restored.is_assigned(topic.id) is True
    assert [candidate.id for candidate in restored.get_updatable_topics()] == [topic.id]


def test_random_select_topics_only_returns_general_and_tool_topics(monkeypatch):
    pref_topic = _build_preference_topic("pref_setup_priority_assign")
    proc_topic = _build_procedural_topic("proc_setup_priority_assign")
    pref_manager = PreferenceTopicManager([pref_topic])
    proc_manager = ProceduralTopicManager([proc_topic])

    monkeypatch.setattr(
        "miletalk.core.preference_manager.get_preference_topic_manager",
        lambda: pref_manager,
    )
    monkeypatch.setattr(
        "miletalk.core.preference_manager.get_procedural_topic_manager",
        lambda: proc_manager,
    )
    monkeypatch.setattr(screenwriter_module.random, "sample", lambda seq, k: list(seq)[:k])

    selected = screenwriter_module.random_select_topics(
        general_topics=[
            GeneralTopic(id="general_weather", name="天气", description="聊聊天气"),
        ],
        tool_topics=[
            ToolCallTopic(id="tool_map", name="导航", description="调用地图工具"),
        ],
        preference_topics=[pref_topic],
        procedural_topics=[proc_topic],
        general_count=1,
        tool_count=1,
        preference_count=1,
        procedural_count=1,
        current_scenario_id="scene_commute_evening",
    )

    assert selected.raw_topic_ids == ["general_weather", "tool_map"]
    assert [topic.id for topic in selected.general_topics] == ["general_weather"]
    assert [topic.id for topic in selected.tool_topics] == ["tool_map"]
    assert selected.preference_topics == []
    assert selected.procedural_topics == []
