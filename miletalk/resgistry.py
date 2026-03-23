# miletalk/resgistry.py
"""
数据注册表

负责加载和管理静态配置数据（场景、话题等）。
工具话题从 tools.py 动态生成。
"""
from __future__ import annotations

from pathlib import Path
from typing import List

import yaml
from pydantic import TypeAdapter

from miletalk.core.models import (
    Condition, Scenario, GeneralTopic, ToolCallTopic,
    PreferenceTopic, ProceduralTopic,
)

BASE_DIR = Path(__file__).resolve().parents[1] / "data"

SCENARIOS_PATH = BASE_DIR / "scenarios.yaml"
CONDITIONS_PATH = BASE_DIR / "conditions.yaml"
TOPICS_PATH = BASE_DIR / "topics.yaml"
PREFERENCE_TOPICS_PATH = BASE_DIR / "preference_topic.yaml"
PROCEDURAL_TOPICS_PATH = BASE_DIR / "procedural_topic.yaml"

# 创建类型适配器
ScenarioListAdapter = TypeAdapter(List[Scenario])
ConditionListAdapter = TypeAdapter(List[Condition])
GeneralTopicListAdapter = TypeAdapter(List[GeneralTopic])
PreferenceTopicListAdapter = TypeAdapter(List[PreferenceTopic])
ProceduralTopicListAdapter = TypeAdapter(List[ProceduralTopic])

# 加载场景
with SCENARIOS_PATH.open(encoding="utf-8") as fp:
    _scenarios_raw = yaml.safe_load(fp)["scenarios"]
    SCENARIOS: List[Scenario] = ScenarioListAdapter.validate_python(_scenarios_raw)

# 加载 conditions
with CONDITIONS_PATH.open(encoding="utf-8") as fp:
    _conditions_raw = yaml.safe_load(fp)["conditions"]
    CONDITIONS: List[Condition] = ConditionListAdapter.validate_python(_conditions_raw)

# 加载通用话题
with TOPICS_PATH.open(encoding="utf-8") as fp:
    _topics_raw = yaml.safe_load(fp)["topics"]
    TOPICS: List[GeneralTopic] = GeneralTopicListAdapter.validate_python(_topics_raw)


# 已由专属 scenario 覆盖的工具，不再生成工具话题
_EXCLUDED_TOOL_NAMES: set[str] = {
    "query_navigation_by_date",
    "query_navigation_by_destination",
    "order_takeout",
}


def _generate_tool_topics_from_tools() -> List[ToolCallTopic]:
    """
    从 tools.py 动态生成工具话题
    
    每个工具生成一个话题，使用工具的 docstring 第一行作为描述。
    已由专属 scenario 覆盖的导航查询类工具会被排除。
    """
    from miletalk.core.tools import ALL_TOOLS
    
    topics = []
    for tool in ALL_TOOLS:
        # 获取工具名和描述
        tool_name = tool.name
        # 跳过已由专属 scenario 覆盖的工具
        if tool_name in _EXCLUDED_TOOL_NAMES:
            continue
        # 从 docstring 提取第一行作为简短描述
        full_desc = tool.description or ""
        # 取第一行或第一句
        short_desc = full_desc.split('\n')[0].strip()
        if '。' in short_desc:
            short_desc = short_desc.split('。')[0] + '。'
        
        topic = ToolCallTopic(
            id=f"tool_{tool_name}",
            name=tool_name,
            description=short_desc,
            related_tools=[tool_name]
        )
        topics.append(topic)
    
    return topics


# 动态生成工具话题（从 tools.py）
TOOL_TOPICS: List[ToolCallTopic] = _generate_tool_topics_from_tools()

# 加载偏好话题
with PREFERENCE_TOPICS_PATH.open(encoding="utf-8") as fp:
    _preference_topics_raw = yaml.safe_load(fp)
    PREFERENCE_TOPICS: List[PreferenceTopic] = PreferenceTopicListAdapter.validate_python(_preference_topics_raw)

# 加载程序性记忆话题
with PROCEDURAL_TOPICS_PATH.open(encoding="utf-8") as fp:
    _procedural_topics_raw = yaml.safe_load(fp)
    PROCEDURAL_TOPICS: List[ProceduralTopic] = ProceduralTopicListAdapter.validate_python(_procedural_topics_raw)

# 原始数据（用于调试）
SCENARIOS_RAW = _scenarios_raw
CONDITIONS_RAW = _conditions_raw
TOPICS_RAW = _topics_raw
TOOL_TOPICS_RAW = [{"id": t.id, "name": t.name, "description": t.description} for t in TOOL_TOPICS]
PREFERENCE_TOPICS_RAW = _preference_topics_raw
PROCEDURAL_TOPICS_RAW = _procedural_topics_raw
