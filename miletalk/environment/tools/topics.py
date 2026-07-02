"""Tool topic projection from executable tool schemas."""
from __future__ import annotations

from typing import List

from miletalk.core.models import ToolCallTopic
from miletalk.environment.tools.catalog import ALL_TOOLS

_EXCLUDED_TOOL_NAMES: set[str] = {
    "query_navigation_by_date",
    "query_navigation_by_destination",
    "order_takeout",
}


def generate_tool_topics_from_tools() -> List[ToolCallTopic]:
    topics: List[ToolCallTopic] = []
    for tool in ALL_TOOLS:
        tool_name = tool.name
        if tool_name in _EXCLUDED_TOOL_NAMES:
            continue
        full_desc = tool.description or ""
        short_desc = full_desc.split("\n")[0].strip()
        if "。" in short_desc:
            short_desc = short_desc.split("。")[0] + "。"
        topics.append(
            ToolCallTopic(
                id=f"tool_{tool_name}",
                name=tool_name,
                description=short_desc,
                related_tools=[tool_name],
            )
        )
    return topics


TOOL_TOPICS: List[ToolCallTopic] = generate_tool_topics_from_tools()
TOOL_TOPICS_RAW = [
    {"id": topic.id, "name": topic.name, "description": topic.description}
    for topic in TOOL_TOPICS
]
