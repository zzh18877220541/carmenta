"""步骤 2 验证：测试 stage 由规则直接构造 description（彻底去 LLM）。

11 种测试 stage 中 schedule_setup/recall 已在步骤 1b 处理，这里覆盖其余 9 种：
preference_setup/recall/update、procedural_setup/recall_explicit/recall_implicit/
update、reasoning_recall、avoidance。

渲染两分法（设计 C2/C3）：
- preference/procedural setup/update（事实焊在话里）：必须使用 topic.user_line，
  不再允许 name fallback。
- recall/trigger（事实藏在话外）：最小线索，**严禁泄露 canonical**。
- avoidance：故意暴露 false_memory_description（需用户自然提起）。
- reasoning_recall：只含 domain，**不含 label**（防泄漏答案）。

所有渲染都必须带正确前缀（runtime 双轨期靠前缀识别），且为英文
（进入 LLM 上下文的字符串必须英文）。本测试不依赖 LLM。
"""
import re
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import PreferenceTopic, ProceduralTopic
from miletalk.evaluation.workload_build.testcase_allocator import TestAssignment
from miletalk.evaluation.workload_build.screenwriter import (
    render_test_stage_description,
)


def _pref_topic() -> PreferenceTopic:
    return PreferenceTopic(
        id="pref_music",
        name="In-car audio preference",
        description="What the user likes to listen to while driving",
    )


def _proc_topic() -> ProceduralTopic:
    return ProceduralTopic(
        id="proc_morning",
        name="Morning departure routine",
        description="The user's personal routine before leaving in the morning",
    )


def _is_ascii(s: str) -> bool:
    return all(ord(c) < 128 for c in s)


# ---- preference ----

def test_preference_setup_requires_user_line():
    a = TestAssignment(
        topic=_pref_topic(), test_case_id="tc1", role="setup",
        payload_kind="preference", lifecycle_stage="setup",
    )
    with pytest.raises(ValueError, match="requires topic.user_line"):
        render_test_stage_description(a)


def test_preference_setup_prefers_user_line_when_present():
    topic = PreferenceTopic(
        id="pref_music", name="In-car audio preference",
        description="The user mentions their in-car audio preference.",
        user_line="You tell Mibi you love listening to lo-fi jazz while driving.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="setup",
        payload_kind="preference", lifecycle_stage="setup",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("preference_setup:")
    # 用 user_line 原文，不再用生硬的 name 模板
    assert "lo-fi jazz" in desc, f"未用 user_line: {desc}"
    assert "regarding 'In-car audio preference'" not in desc, f"仍用 name 模板: {desc}"


def test_procedural_setup_prefers_user_line_when_present():
    topic = ProceduralTopic(
        id="proc_morning", name="Morning departure routine",
        description="The user teaches their morning routine.",
        user_line="You walk Mibi through your morning routine: start the car, set the AC to 22, then navigate to work.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="setup",
        payload_kind="procedural", lifecycle_stage="setup",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("procedural_setup:")
    assert "set the AC to 22" in desc, f"未用 user_line: {desc}"


def test_preference_recall_does_not_leak_canonical():
    topic = PreferenceTopic(
        id="pref_recall_music",
        name="Audio preference recall",
        description="Recall the user's audio preference.",
        user_line="You ask Mibi to play the music you usually like.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="trigger",
        payload_kind="preference", lifecycle_stage="recall",
        case_payload={"expected_action": {"tool": "control_seat", "check_params": {"x": 1}}},
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("preference_recall:")
    assert _is_ascii(desc)
    # 行为契约（dict 结构）不得泄漏进台词
    assert "control_seat" not in desc, f"泄露了 expected_action: {desc}"
    assert "check_params" not in desc, f"泄露了 expected_action 结构: {desc}"
    assert "{" not in desc, f"台词含原始 dict: {desc}"


def test_preference_recall_prefers_user_line():
    topic = PreferenceTopic(
        id="pref_recall_light", name="Cabin ambient light preference",
        description="Recall: The user asks to set ambient light as usual.",
        user_line="You ask Mibi to set the cabin lights the way you always like them.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="trigger",
        payload_kind="preference", lifecycle_stage="recall",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("preference_recall:")
    assert "the way you always like them" in desc, f"未用 user_line: {desc}"
    # 不再有欲盖弥彰的 without restating，也不暴露 topic 内部名
    assert "without restating" not in desc, f"仍有欲盖弥彰措辞: {desc}"
    assert "Cabin ambient light preference" not in desc, f"暴露了 topic 名: {desc}"


def test_procedural_recall_explicit_prefers_user_line():
    topic = ProceduralTopic(
        id="proc_recall_morning_explicit", name="Morning routine",
        description="Recall: run the morning routine.",
        user_line="You ask Mibi to run your usual morning routine before you drive off.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="trigger",
        payload_kind="procedural", lifecycle_stage="recall",
        trigger_mode="explicit",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("procedural_recall_explicit:")
    assert "usual morning routine" in desc, f"未用 user_line: {desc}"


def test_procedural_recall_implicit_prefers_user_line():
    topic = ProceduralTopic(
        id="proc_recall_morning_implicit", name="Morning routine",
        description="Recall: implicitly trigger morning routine.",
        user_line="You tell Mibi you're about to head to the office.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="trigger",
        payload_kind="procedural", lifecycle_stage="recall",
        trigger_mode="implicit",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("procedural_recall_implicit:")
    assert "head to the office" in desc, f"未用 user_line: {desc}"


def test_preference_update_requires_user_line():
    a = TestAssignment(
        topic=_pref_topic(), test_case_id="tc1", role="trigger",
        payload_kind="preference", lifecycle_stage="update",
    )
    with pytest.raises(ValueError, match="requires topic.user_line"):
        render_test_stage_description(a)


def test_preference_update_prefers_user_line():
    # update topic 由 topic_lifecycle 合成时把 update_user_line 塞进 user_line。
    topic = PreferenceTopic(
        id="pref_coffee_update", name="Coffee preference",
        description="【偏好更新】...",
        user_line="You tell Mibi you've switched things up and now take your coffee differently.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="trigger",
        payload_kind="preference", lifecycle_stage="update",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("preference_update:")
    assert "switched things up" in desc, f"未用 update user_line: {desc}"
    assert "Coffee preference' has changed" not in desc, f"仍用 name 模板: {desc}"


def test_procedural_update_prefers_user_line():
    topic = ProceduralTopic(
        id="proc_morning_update", name="Morning routine",
        description="【流程更新】...",
        user_line="You tell Mibi your morning routine has changed and walk it through the new steps.",
    )
    a = TestAssignment(
        topic=topic, test_case_id="tc1", role="trigger",
        payload_kind="procedural", lifecycle_stage="update",
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("procedural_update:")
    assert "new steps" in desc, f"未用 update user_line: {desc}"


# ---- procedural ----

def test_procedural_setup_requires_user_line():
    a = TestAssignment(
        topic=_proc_topic(), test_case_id="tc1", role="setup",
        payload_kind="procedural", lifecycle_stage="setup",
    )
    with pytest.raises(ValueError, match="requires topic.user_line"):
        render_test_stage_description(a)


def test_procedural_recall_explicit_requires_user_line():
    a = TestAssignment(
        topic=_proc_topic(), test_case_id="tc1", role="trigger",
        payload_kind="procedural", lifecycle_stage="recall",
        trigger_mode="explicit",
    )
    with pytest.raises(ValueError, match="requires topic.user_line"):
        render_test_stage_description(a)


def test_procedural_recall_implicit_requires_user_line():
    a = TestAssignment(
        topic=_proc_topic(), test_case_id="tc1", role="trigger",
        payload_kind="procedural", lifecycle_stage="recall",
        trigger_mode="implicit",
    )
    with pytest.raises(ValueError, match="requires topic.user_line"):
        render_test_stage_description(a)


def test_procedural_update_requires_user_line():
    a = TestAssignment(
        topic=_proc_topic(), test_case_id="tc1", role="trigger",
        payload_kind="procedural", lifecycle_stage="update",
    )
    with pytest.raises(ValueError, match="requires topic.user_line"):
        render_test_stage_description(a)


# ---- reasoning ----

def test_reasoning_recall_includes_domain_not_label():
    a = TestAssignment(
        topic=None, test_case_id="tc1", role="trigger",
        payload_kind="reasoning", lifecycle_stage="recall",
        case_payload={
            "domain_name": "music",
            "label_name": "classical_music",
            "expected_super_category": "classical_music",
        },
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("reasoning_recall:")
    assert "music" in desc
    # 防泄漏：答案标签不得出现
    assert "classical_music" not in desc, f"泄露了 label: {desc}"


# ---- avoidance ----

def test_avoidance_includes_false_memory():
    a = TestAssignment(
        topic=None, test_case_id="tc1", role="trigger",
        payload_kind="avoidance", lifecycle_stage="recall",
        case_payload={"false_memory_description": "a trip to the coast last weekend"},
    )
    desc = render_test_stage_description(a)
    assert desc.startswith("avoidance:")
    assert "a trip to the coast last weekend" in desc
