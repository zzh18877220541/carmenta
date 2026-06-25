"""步骤 3 验证：非测试 stage 由规则模板生成，screenwriter 完全去 LLM。

generate_script 不再 invoke LLM。非测试 stage（开场寒暄 / general 闲聊 /
tool_call 工具 / 收尾）由规则模板生成，测试 stage 仍由 render_test_stages
覆写/补插。所有 description 为英文。

验证：
  1. _rule_generate_stages 产出开场 + general×N + tool×N + 收尾骨架，纯英文。
  2. 开场含 destination，收尾含 destination + parking 线索。
  3. general/tool stage 含对应 topic 名。
  4. ScreenwriterAgent 可无参构造（不注入 LLM），不连 LLM API。

本测试不依赖 LLM。
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import GeneralTopic, ToolCallTopic, Scenario
from miletalk.evaluation.workload_build.screenwriter import (
    _rule_generate_stages,
    ScreenwriterAgent,
)


def _is_ascii(s: str) -> bool:
    return all(ord(c) < 128 for c in s)


def _scenario() -> Scenario:
    return Scenario(
        id="scene_commute_to_work",
        name="Commute to Work",
        description="On a weekday morning the user drives to work",
        interval=30,
        origin="home",
        destination="work",
    )


def _general() -> GeneralTopic:
    return GeneralTopic(id="sports", name="Sports", description="Chatting about matches and teams")


def _tool() -> ToolCallTopic:
    return ToolCallTopic(
        id="tool_weather", name="Weather query",
        description="Check the weather forecast", related_tools=["get_weather"],
    )


def test_rule_generate_stages_has_opening_and_closing_with_destination():
    stages = _rule_generate_stages(
        scenario=_scenario(),
        schedule_type="standard",
        general_topics=[_general()],
        tool_topics=[_tool()],
    )
    descs = [s.description for s in stages]
    joined = " || ".join(descs)
    assert _is_ascii(joined), f"非英文: {joined}"
    # 开场含 destination
    assert any("work" in d and "Mibi" in d for d in descs), f"缺开场: {descs}"
    # 收尾含 parking 线索
    assert any("parking" in d.lower() for d in descs), f"缺收尾: {descs}"


def test_rule_generate_stages_includes_general_and_tool_topics():
    stages = _rule_generate_stages(
        scenario=_scenario(),
        schedule_type="standard",
        general_topics=[_general()],
        tool_topics=[_tool()],
    )
    joined = " || ".join(s.description for s in stages)
    assert "Sports" in joined or "sports" in joined, f"缺 general topic: {joined}"
    assert "Weather query" in joined or "weather" in joined.lower(), f"缺 tool topic: {joined}"


def test_rule_generate_stages_respects_topic_counts():
    g = [_general(), GeneralTopic(id="food", name="Food", description="d")]
    t = [_tool()]
    stages = _rule_generate_stages(
        scenario=_scenario(),
        schedule_type="standard",
        general_topics=g,
        tool_topics=t,
    )
    # 2 general + 1 tool + 开场 + 收尾 = 5
    assert len(stages) == len(g) + len(t) + 2, f"stage 数不对: {len(stages)}"


def test_screenwriter_agent_constructs_without_llm():
    # 去 LLM 后应可无参构造，不依赖 LLM 实例
    agent = ScreenwriterAgent()
    assert agent is not None
    assert not hasattr(agent, "chains") or not agent.__dict__.get("chains")
