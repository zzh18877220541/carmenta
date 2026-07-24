"""步骤 3 验证：非测试 stage 由规则模板生成，screenwriter 完全去 LLM。

generate_script 不再 invoke LLM。非测试 stage（开场寒暄 / general 闲聊 /
tool_call 工具 / 收尾）由规则模板生成。

需求增强（2026-06-26）：
  - tool stage 用自然语言意图，不暴露工具名/技术描述。
  - general/tool/test stage 顺序随机打散，不固定 chat→ask→setup。
  - New Car Pickup 等场景开场后有场景专属寒暄。
  - 不截断展示（display 由 builder 负责，这里只保证内容完整）。

本测试不依赖 LLM。
"""
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    GeneralTopic,
    ProceduralTopic,
    Scenario,
    Stage,
    StandardSchedule,
    ToolCallTopic,
)
from miletalk.evaluation.workload_build.testcase_allocator import TestAssignment
from miletalk.evaluation.workload_build.screenwriter import (
    _rule_generate_stages,
    _tool_intent_phrase,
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


def _tool(tool_name="get_weather") -> ToolCallTopic:
    return ToolCallTopic(
        id=f"tool_{tool_name}", name=tool_name,
        description="some technical tool description", related_tools=[tool_name],
    )


def _gen(scenario=None, general=None, tools=None, tests=None, seed=0):
    return _rule_generate_stages(
        scenario=scenario or _scenario(),
        schedule_type="standard",
        general_topics=general if general is not None else [_general()],
        tool_topics=tools if tools is not None else [_tool()],
        test_descriptions=tests or [],
        rng=random.Random(seed),
    )


def test_opening_and_closing_with_destination():
    stages = _gen()
    descs = [s.description for s in stages]
    joined = " || ".join(descs)
    assert _is_ascii(joined), f"非英文: {joined}"
    assert descs[0].count("Mibi") and "work" in descs[0], f"开场不对: {descs[0]}"
    assert "parking" in descs[-1].lower(), f"收尾不对: {descs[-1]}"


def test_tool_stage_uses_natural_language_not_tool_name():
    stages = _gen(tools=[_tool("make_phone_call")])
    joined = " || ".join(s.description for s in stages)
    # 不暴露工具名和技术描述
    assert "make_phone_call" not in joined, f"暴露工具名: {joined}"
    assert "some technical tool description" not in joined, f"暴露技术描述: {joined}"
    # 含自然语言意图（打电话）
    assert "phone" in joined.lower() or "call" in joined.lower(), f"缺自然语言意图: {joined}"


def test_tool_intent_phrase_covers_known_tools():
    # 已知工具都应有自然语言意图，不回退到工具名
    for tname in ["make_phone_call", "get_weather", "query_traffic", "music_play"]:
        phrase = _tool_intent_phrase(tname)
        assert phrase, f"{tname} 无意图"
        assert tname not in phrase, f"{tname} 意图里仍含工具名: {phrase}"
        assert _is_ascii(phrase)


def test_ip_location_phrase_does_not_imply_general_web_lookup():
    phrase = _tool_intent_phrase("ip_location").lower()

    assert "ip address" in phrase
    assert "look something up" not in phrase
    assert "web" not in phrase
    assert "search" not in phrase


def test_test_descriptions_are_interspersed_not_all_at_end():
    # 给若干 general/tool + test，test 不应总在末尾（收尾之前）
    tests = ["preference_setup: You tell Mibi about your preference regarding 'X'."]
    g = [_general(), GeneralTopic(id="food", name="Food", description="d")]
    t = [_tool("get_weather"), _tool("music_play")]
    # 多个种子里，至少有一个把 test 排在非倒数第二位（即被打散）
    positions = set()
    for seed in range(10):
        stages = _gen(general=g, tools=t, tests=tests, seed=seed)
        descs = [s.description for s in stages]
        idx = next(i for i, d in enumerate(descs) if d.startswith("preference_setup:"))
        positions.add(idx)
    # 收尾在最后一位；若 test 总是固定位置说明没打散
    assert len(positions) > 1, f"test stage 位置未被打散: {positions}"


def test_all_test_descriptions_present():
    tests = [
        "preference_setup: A",
        "procedural_setup: B",
    ]
    stages = _gen(tests=tests)
    joined = " || ".join(s.description for s in stages)
    assert "preference_setup: A" in joined
    assert "procedural_setup: B" in joined


def test_new_car_pickup_has_scene_smalltalk_after_opening():
    sc = Scenario(
        id="scene_new_car_pickup", name="New Car Pickup",
        description="The user just picked up a new car", interval=30,
        origin="dealership", destination="home",
    )
    stages = _gen(scenario=sc)
    descs = [s.description for s in stages]
    # 开场之后应有一句关于新车的寒暄，再导航回家
    joined = " || ".join(descs)
    assert any("new car" in d.lower() for d in descs[1:3]), f"缺新车寒暄: {descs}"


def test_procedural_implicit_recall_is_scenario_opening():
    agent = ScreenwriterAgent()
    schedule = StandardSchedule(
        scenario=Scenario(
            id="scene_commute_to_home",
            name="Commute Home",
            description="The user wraps up the workday and drives home.",
            interval=60,
            origin="work",
            destination="home",
        ),
        template_context={
            "layout": "weekday_template",
            "day_index": 1,
            "calendar_date": "2024-06-17",
            "day_type": "workday",
            "slot_tag": "workday_commute_return",
            "time_bucket": "evening",
            "is_optional": False,
        },
    )
    topic = ProceduralTopic(
        id="proc_recall_evening_implicit",
        name="Procedural Memory - Evening Commute Routine",
        description="Implicit recall for the evening commute routine.",
        user_line="You tell Mibi you're done with work and heading home now.",
    )
    assignment = TestAssignment(
        topic=topic,
        test_case_id="proc-chain-test:implicit-s1",
        role="trigger",
        trigger_mode="implicit",
        payload_kind="procedural",
        lifecycle_stage="implicit_recall",
    )

    script = agent.generate_script(
        schedule=schedule,
        topic_assignments=[assignment],
        topic_counts={"general_count": 0, "tool_count": 0},
    )
    descs = [stage.description for stage in script.stages]

    assert descs[0].startswith("procedural_recall_implicit:"), descs
    assert "done with work" in descs[0]
    assert not descs[0].startswith("You wake up Mibi"), descs


def test_screenwriter_agent_constructs_without_llm():
    agent = ScreenwriterAgent()
    assert agent is not None
    assert not hasattr(agent, "chains") or not agent.__dict__.get("chains")
