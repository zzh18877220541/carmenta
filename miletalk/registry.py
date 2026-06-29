# miletalk/registry.py
"""
数据注册表

负责加载和管理静态配置数据（场景、话题等）。
YAML → (Topic, CompilationSpec, ChainBlueprint) 三元拆分。
工具话题从 tools.py 动态生成。
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml
from pydantic import TypeAdapter

from miletalk.core.models import (
    Condition, Scenario, GeneralTopic, ToolCallTopic,
    PreferenceTopic, ProceduralTopic, ScheduleTopic,
)
from miletalk.evaluation.benchmark.compilation_spec import (
    TopicCompilationSpec,
    TopicChainBlueprint,
)

BASE_DIR = Path(__file__).resolve().parents[1] / "data"

SCENARIOS_PATH = BASE_DIR / "scenarios.yaml"
CONDITIONS_PATH = BASE_DIR / "conditions.yaml"
TOPICS_PATH = BASE_DIR / "topics.yaml"
PREFERENCE_TOPICS_PATH = BASE_DIR / "preference_topic.yaml"
PROCEDURAL_TOPICS_PATH = BASE_DIR / "procedural_topic.yaml"
SCHEDULE_POOL_PATH = BASE_DIR / "schedule_pool.yaml"

ScenarioListAdapter = TypeAdapter(List[Scenario])
ConditionListAdapter = TypeAdapter(List[Condition])
GeneralTopicListAdapter = TypeAdapter(List[GeneralTopic])
ScheduleTopicAdapter = TypeAdapter(ScheduleTopic)

# YAML 中的编译期字段名集合——加载时从 raw dict 中剥离
_COMPILATION_FIELDS = {
    "candidate_values", "update_replacements", "render_hints",
    "benchmark_steps", "step_parameters",
}
_CHAIN_BLUEPRINT_FIELDS = {"linked_recall_topic"}
_RUNTIME_STATE_FIELDS = {
    "old_value_summary",
    "linked_update_scenario_ids", "linked_verify_scenario_ids",
}


def _split_topic_yaml(raw_list: List[Dict[str, Any]]) -> Tuple[
    List[Dict[str, Any]],
    List[TopicCompilationSpec],
    List[TopicChainBlueprint],
]:
    """将原始 YAML dicts 拆分为域字段、编译规格、链蓝图三部分。"""
    domain_dicts: List[Dict[str, Any]] = []
    compilation_specs: List[TopicCompilationSpec] = []
    chain_blueprints: List[TopicChainBlueprint] = []

    for raw in raw_list:
        topic_id = raw["id"]
        domain = {}
        comp_fields: Dict[str, Any] = {"topic_id": topic_id}
        bp_fields: Dict[str, Any] = {"topic_id": topic_id}

        for key, value in raw.items():
            if key in _COMPILATION_FIELDS:
                comp_fields[key] = value
            elif key in _CHAIN_BLUEPRINT_FIELDS:
                recall_ids = []
                recall_user_lines: Dict[str, str] = {}
                if isinstance(value, list):
                    for entry in value:
                        if isinstance(entry, dict) and "id" in entry:
                            rid = entry["id"]
                            recall_ids.append(rid)
                            ul = entry.get("user_line")
                            if ul:
                                recall_user_lines[rid] = ul
                bp_fields["recall_topic_ids"] = recall_ids
                bp_fields["recall_user_lines"] = recall_user_lines
            elif key in _RUNTIME_STATE_FIELDS:
                pass
            else:
                domain[key] = value

        domain_dicts.append(domain)

        has_comp = any(k != "topic_id" for k in comp_fields if comp_fields.get(k))
        if has_comp:
            compilation_specs.append(TopicCompilationSpec(**comp_fields))

        has_bp = bool(bp_fields.get("recall_topic_ids"))
        if has_bp:
            chain_blueprints.append(TopicChainBlueprint(**bp_fields))

    return domain_dicts, compilation_specs, chain_blueprints


def _hydrate_pre_memory_ids(
    raw_scenarios: List[Dict[str, Any]],
    schedule_pool: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """把 scenarios.yaml 中的 schedule topic id 补成运行时 ScheduleTopic。"""
    hydrated: List[Dict[str, Any]] = []
    for scenario in raw_scenarios:
        item = dict(scenario)
        pre_memories = item.get("pre_memories") or []
        if pre_memories:
            item["pre_memories"] = [
                _build_schedule_topic_dict(entry, schedule_pool, item["id"])
                for entry in pre_memories
            ]
        hydrated.append(item)
    return hydrated


def _build_schedule_topic_dict(
    entry: Any,
    schedule_pool: Dict[str, Any],
    scenario_id: str,
) -> Dict[str, Any]:
    if isinstance(entry, str):
        topic_id = entry
    elif isinstance(entry, dict):
        topic_id = entry.get("id")
    else:
        raise ValueError(f"scenario {scenario_id} has invalid pre_memory entry: {entry!r}")

    schema = schedule_pool.get(topic_id)
    if not isinstance(schema, dict):
        raise ValueError(
            f"scenario {scenario_id} references unknown schedule_pool topic: {topic_id}"
        )

    topic = {
        "id": topic_id,
        "name": schema.get("title") or topic_id,
        "description": schema.get("description") or "",
    }
    return ScheduleTopicAdapter.validate_python(topic).model_dump(mode="python")


# 加载 schedule topic schema（用于 AnswerGenerator，也作为 scenario pre_memory id catalog）
with SCHEDULE_POOL_PATH.open(encoding="utf-8") as fp:
    _schedule_pool_raw = yaml.safe_load(fp) or {}


# 加载场景
with SCENARIOS_PATH.open(encoding="utf-8") as fp:
    _scenarios_raw = yaml.safe_load(fp)["scenarios"]
    _scenarios_hydrated = _hydrate_pre_memory_ids(_scenarios_raw, _schedule_pool_raw)
    SCENARIOS: List[Scenario] = ScenarioListAdapter.validate_python(_scenarios_hydrated)

# 加载 conditions
with CONDITIONS_PATH.open(encoding="utf-8") as fp:
    _conditions_raw = yaml.safe_load(fp)["conditions"]
    CONDITIONS: List[Condition] = ConditionListAdapter.validate_python(_conditions_raw)

# 加载通用话题
with TOPICS_PATH.open(encoding="utf-8") as fp:
    _topics_raw = yaml.safe_load(fp)["topics"]
    TOPICS: List[GeneralTopic] = GeneralTopicListAdapter.validate_python(_topics_raw)

_EXCLUDED_TOOL_NAMES: set[str] = {
    "query_navigation_by_date",
    "query_navigation_by_destination",
    "order_takeout",
}


def _generate_tool_topics_from_tools() -> List[ToolCallTopic]:
    from miletalk.core.tools import ALL_TOOLS
    topics = []
    for tool in ALL_TOOLS:
        tool_name = tool.name
        if tool_name in _EXCLUDED_TOOL_NAMES:
            continue
        full_desc = tool.description or ""
        short_desc = full_desc.split('\n')[0].strip()
        if '。' in short_desc:
            short_desc = short_desc.split('。')[0] + '。'
        topic = ToolCallTopic(
            id=f"tool_{tool_name}",
            name=tool_name,
            description=short_desc,
            related_tools=[tool_name],
        )
        topics.append(topic)
    return topics


TOOL_TOPICS: List[ToolCallTopic] = _generate_tool_topics_from_tools()

# 加载偏好话题（三元拆分）
with PREFERENCE_TOPICS_PATH.open(encoding="utf-8") as fp:
    _preference_topics_raw = yaml.safe_load(fp)
    _pref_domain, PREFERENCE_COMPILATION_SPECS, PREFERENCE_CHAIN_BLUEPRINTS = _split_topic_yaml(_preference_topics_raw)
    _PrefAdapter = TypeAdapter(List[PreferenceTopic])
    PREFERENCE_TOPICS: List[PreferenceTopic] = _PrefAdapter.validate_python(_pref_domain)

# 加载程序性记忆话题（三元拆分）
with PROCEDURAL_TOPICS_PATH.open(encoding="utf-8") as fp:
    _procedural_topics_raw = yaml.safe_load(fp)
    _proc_domain, PROCEDURAL_COMPILATION_SPECS, PROCEDURAL_CHAIN_BLUEPRINTS = _split_topic_yaml(_procedural_topics_raw)
    _ProcAdapter = TypeAdapter(List[ProceduralTopic])
    PROCEDURAL_TOPICS: List[ProceduralTopic] = _ProcAdapter.validate_python(_proc_domain)

# 合并编译规格和蓝图
ALL_COMPILATION_SPECS: List[TopicCompilationSpec] = PREFERENCE_COMPILATION_SPECS + PROCEDURAL_COMPILATION_SPECS
ALL_CHAIN_BLUEPRINTS: List[TopicChainBlueprint] = PREFERENCE_CHAIN_BLUEPRINTS + PROCEDURAL_CHAIN_BLUEPRINTS

# 原始数据（用于调试）
SCENARIOS_RAW = _scenarios_raw
SCHEDULE_POOL_RAW = _schedule_pool_raw
CONDITIONS_RAW = _conditions_raw
TOPICS_RAW = _topics_raw
TOOL_TOPICS_RAW = [{"id": t.id, "name": t.name, "description": t.description} for t in TOOL_TOPICS]
PREFERENCE_TOPICS_RAW = _preference_topics_raw
PROCEDURAL_TOPICS_RAW = _procedural_topics_raw
