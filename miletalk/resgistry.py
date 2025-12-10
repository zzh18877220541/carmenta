# data/resgistry.py
from __future__ import annotations

import json
from pathlib import Path
from typing import List

import yaml
from pydantic import TypeAdapter

from miletalk.core.models import Scenario, GeneralTopic, ToolCallTopic, ToolCall

BASE_DIR = Path(__file__).resolve().parents[1] / "data"

SCENARIOS_PATH = BASE_DIR / "scenatios.yaml"
TOPICS_PATH = BASE_DIR / "topics.yaml"
TOOL_TOPICS_PATH = BASE_DIR / "tool_topics.yaml"
TOOLS_CUR_PATH = BASE_DIR / "tools_cur.json"
TOOLS_PATH = BASE_DIR / "tools.json"

# 创建类型适配器
ScenarioListAdapter = TypeAdapter(List[Scenario])
GeneralTopicListAdapter = TypeAdapter(List[GeneralTopic])
ToolCallTopicListAdapter = TypeAdapter(List[ToolCallTopic])
ToolCallListAdapter = TypeAdapter(List[ToolCall])

with SCENARIOS_PATH.open(encoding="utf-8") as fp:
    _scenarios_raw = yaml.safe_load(fp)["scenarios"]
    SCENARIOS: List[Scenario] = ScenarioListAdapter.validate_python(_scenarios_raw)

with TOPICS_PATH.open(encoding="utf-8") as fp:
    _topics_raw = yaml.safe_load(fp)["topics"]
    TOPICS: List[GeneralTopic] = GeneralTopicListAdapter.validate_python(_topics_raw)

with TOOL_TOPICS_PATH.open(encoding="utf-8") as fp:
    _tool_topics_raw = yaml.safe_load(fp)["tool_topics"]
    TOOL_TOPICS: List[ToolCallTopic] = ToolCallTopicListAdapter.validate_python(_tool_topics_raw)

with TOOLS_CUR_PATH.open(encoding="utf-8") as fp:
    _tools_cur_raw = json.load(fp)
    TOOLS_CUR: List[ToolCall] = ToolCallListAdapter.validate_python(_tools_cur_raw)

with TOOLS_PATH.open(encoding="utf-8") as fp:
    TOOLS = json.load(fp)

SCENARIOS_RAW = _scenarios_raw
TOPICS_RAW = _topics_raw
TOOL_TOPICS_RAW = _tool_topics_raw
TOOLS_CUR_RAW = _tools_cur_raw
