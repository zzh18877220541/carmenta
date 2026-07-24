"""步骤 2 组装层验证：render_test_stages 按 topic_assignments 规则构造测试 stage。

规则直接构造（彻底去 LLM）：测试 stage 的存在性与内容都由规则保证——
- 已有对应前缀的 stage：原地覆写为规则 description。
- LLM 漏生成的测试 stage：补插进 stages，保证 contract 满足。
- 非测试 stage（general/tool 等）：不受影响。

本测试不依赖 LLM。
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    PreferenceTopic,
    ProceduralTopic,
    Scenario,
    Script,
    Stage,
    StageTestRef,
    StandardSchedule,
    SessionTestBinding,
    TestSessionRole,
)
from miletalk.evaluation.cases.resolver import stage_ref_matches_binding, sync_stage_test_refs_for_script
from miletalk.evaluation.workload_build.testcase_allocator import TestAssignment
from miletalk.evaluation.workload_build.screenwriter import render_test_stages
from miletalk.evaluation.stage_prefixes import match_stage_prefix


def _pref(stage):
    user_line = (
        "You tell Mibi about the music you like while driving."
        if stage == "setup"
        else "You ask Mibi to play the music you usually like."
    )
    return TestAssignment(
        topic=PreferenceTopic(
            id="pref_music",
            name="Audio preference",
            description="d",
            user_line=user_line,
        ),
        test_case_id="tc1", role="setup" if stage == "setup" else "trigger",
        payload_kind="preference", lifecycle_stage=stage,
    )


def _prefixes(stages):
    out = []
    for s in stages:
        spec = match_stage_prefix((s.user_description or s.description or "").strip())
        out.append(spec.prefix if spec else None)
    return out


def test_overwrites_existing_prefixed_stage_in_place():
    stages = [
        Stage(description="general: chit chat"),
        Stage(description="preference_setup: vague llm wording"),
    ]
    render_test_stages(stages, [_pref("setup")], user_profile=None, schedule=None)
    # general 不动，preference_setup 被规则覆写
    assert stages[0].description == "general: chit chat"
    assert stages[1].description.startswith("preference_setup:")
    assert "music you like" in stages[1].description
    assert stages[1].test_refs
    assert stages[1].test_refs[0].test_id == "tc1"
    assert stages[1].test_refs[0].payload_kind == "preference"
    assert stages[1].test_refs[0].lifecycle_stage == "setup"


def test_inserts_missing_test_stage():
    # LLM 完全漏掉 preference_setup，规则应补插
    stages = [Stage(description="general: chit chat")]
    render_test_stages(stages, [_pref("setup")], user_profile=None, schedule=None)
    prefixes = _prefixes(stages)
    assert "preference_setup:" in prefixes, f"未补插测试 stage: {prefixes}"
    inserted = next(s for s in stages if (s.description or "").startswith("preference_setup:"))
    assert inserted.test_refs
    assert inserted.test_refs[0].test_id == "tc1"


def test_contract_satisfied_for_multiple_assignments():
    # 两个偏好链：setup + recall，规则保证两个前缀都出现
    stages = [Stage(description="general: chit chat")]
    render_test_stages(
        stages,
        [_pref("setup"), _pref("recall")],
        user_profile=None,
        schedule=None,
    )
    prefixes = set(_prefixes(stages))
    assert "preference_setup:" in prefixes
    assert "preference_recall:" in prefixes
    recall_stage = next(s for s in stages if (s.description or "").startswith("preference_recall:"))
    assert recall_stage.test_refs[0].role == "trigger"
    assert recall_stage.test_refs[0].is_primary is True


def test_non_test_stages_untouched():
    stages = [
        Stage(description="general: weather"),
        Stage(description="tool_call: check calendar"),
    ]
    render_test_stages(stages, [], user_profile=None, schedule=None)
    assert stages[0].description == "general: weather"
    assert stages[1].description == "tool_call: check calendar"


def test_sync_stage_test_refs_backfills_answer_spec_id():
    ref = StageTestRef(
        test_id="tc1",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_music",
        payload_kind="preference",
        lifecycle_stage="recall",
    )
    script = Script(
        schedule=StandardSchedule(scenario=Scenario(id="scene", name="Scene", interval=30)),
        stages=[Stage(description="You ask about music.", test_refs=[ref])],
    )
    binding = SessionTestBinding(
        test_id="tc1",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_music",
        payload_kind="preference",
        lifecycle_stage="recall",
        answer_spec_id="tc1:preference:recall",
    )

    sync_stage_test_refs_for_script(script, [binding])

    assert script.stages[0].test_refs[0].answer_spec_id == "tc1:preference:recall"


def test_stage_ref_matching_respects_role_and_primary_flag():
    ref = StageTestRef(
        test_id="tc1",
        role=TestSessionRole.SETUP,
        is_primary=False,
        topic_id="pref_music",
        payload_kind="preference",
        lifecycle_stage="setup",
    )
    setup_binding = SessionTestBinding(
        test_id="tc1",
        role=TestSessionRole.SETUP,
        is_primary=False,
        topic_id="pref_music",
        payload_kind="preference",
        lifecycle_stage="setup",
    )
    trigger_binding = SessionTestBinding(
        test_id="tc1",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_music",
        payload_kind="preference",
        lifecycle_stage="setup",
    )

    assert stage_ref_matches_binding(ref, setup_binding)
    assert not stage_ref_matches_binding(ref, trigger_binding)
