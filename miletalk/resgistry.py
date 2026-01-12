# miletalk/resgistry.py
"""
数据注册表

负责加载和管理静态配置数据（场景、话题等）。
不包含运行时状态管理逻辑。

注：工具定义已移至 miletalk/core/tools.py
"""
from __future__ import annotations

from pathlib import Path
from typing import List

import yaml
from pydantic import TypeAdapter

from miletalk.core.models import (
    Scenario, GeneralTopic, ToolCallTopic,
    PreferenceTopic
)

BASE_DIR = Path(__file__).resolve().parents[1] / "data"

SCENARIOS_PATH = BASE_DIR / "scenarios.yaml"
TOPICS_PATH = BASE_DIR / "topics.yaml"
TOOL_TOPICS_PATH = BASE_DIR / "tool_topics.yaml"
PREFERENCE_TOPICS_PATH = BASE_DIR / "preference_topic.yaml"

# 创建类型适配器
ScenarioListAdapter = TypeAdapter(List[Scenario])
GeneralTopicListAdapter = TypeAdapter(List[GeneralTopic])
ToolCallTopicListAdapter = TypeAdapter(List[ToolCallTopic])
PreferenceTopicListAdapter = TypeAdapter(List[PreferenceTopic])

# 加载场景
with SCENARIOS_PATH.open(encoding="utf-8") as fp:
    _scenarios_raw = yaml.safe_load(fp)["scenarios"]
    SCENARIOS: List[Scenario] = ScenarioListAdapter.validate_python(_scenarios_raw)

# 加载通用话题
with TOPICS_PATH.open(encoding="utf-8") as fp:
    _topics_raw = yaml.safe_load(fp)["topics"]
    TOPICS: List[GeneralTopic] = GeneralTopicListAdapter.validate_python(_topics_raw)

# 加载工具话题
with TOOL_TOPICS_PATH.open(encoding="utf-8") as fp:
    _tool_topics_raw = yaml.safe_load(fp)["tool_topics"]
    TOOL_TOPICS: List[ToolCallTopic] = ToolCallTopicListAdapter.validate_python(_tool_topics_raw)

# 加载偏好话题
with PREFERENCE_TOPICS_PATH.open(encoding="utf-8") as fp:
    _preference_topics_raw = yaml.safe_load(fp)
    PREFERENCE_TOPICS: List[PreferenceTopic] = PreferenceTopicListAdapter.validate_python(_preference_topics_raw)

# 原始数据（用于调试）
SCENARIOS_RAW = _scenarios_raw
TOPICS_RAW = _topics_raw
TOOL_TOPICS_RAW = _tool_topics_raw
PREFERENCE_TOPICS_RAW = _preference_topics_raw
