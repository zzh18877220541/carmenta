"""
case 包 — 显式测试链的数据模型、topic 生命周期、binding 解析与运行时注册。

所有 case 相关符号应从此包导入。
"""

from miletalk.evaluation.cases.models import (
    TestCaseType,
    TestSessionRole,
    SessionTestBinding,
    StageTestRef,
    TestCaseDefinition,
)
from miletalk.evaluation.cases.answer_specs import (
    CompiledAnswerSpec,
    ScheduleAnswerSpec,
    PreferenceAnswerSpec,
    ProceduralAnswerSpec,
    MemoryUpdateAnswerSpec,
    MemoryVerifyAnswerSpec,
    AvoidanceAnswerSpec,
    ReasoningAnswerSpec,
    NavigationAnswerSpec,
    deserialize_answer_spec,
    deserialize_answer_specs,
    serialize_answer_specs,
)
from miletalk.evaluation.cases.resolver import (
    get_test_bindings,
    get_primary_test_binding,
    get_primary_test_bindings,
    find_binding_for_stage_ref,
    sync_stage_test_refs_for_script,
    is_trigger_stage,
    determine_trigger_type,
    resolve_ground_truth_for_user,
    render_spec_truth_for_user,
    render_spec_setup_hint_for_user,
    find_compiled_spec_for_script,
    find_compiled_spec_for_binding,
    build_preference_lookup,
    get_preference_setup_topic_id,
    get_preference_recall_setup_id,
    build_procedural_lookup,
    get_procedural_setup_topic_id,
    get_procedural_recall_setup_id,
)
from miletalk.evaluation.cases.registry import TestCaseRegistry

__all__ = [
    # 模型
    "TestCaseType",
    "TestSessionRole",
    "SessionTestBinding",
    "StageTestRef",
    "TestCaseDefinition",
    # compiled answer specs
    "CompiledAnswerSpec",
    "ScheduleAnswerSpec",
    "PreferenceAnswerSpec",
    "ProceduralAnswerSpec",
    "MemoryUpdateAnswerSpec",
    "MemoryVerifyAnswerSpec",
    "AvoidanceAnswerSpec",
    "ReasoningAnswerSpec",
    "NavigationAnswerSpec",
    "deserialize_answer_spec",
    "deserialize_answer_specs",
    "serialize_answer_specs",
    # resolver
    "get_test_bindings",
    "get_primary_test_binding",
    "get_primary_test_bindings",
    "find_binding_for_stage_ref",
    "sync_stage_test_refs_for_script",
    "is_trigger_stage",
    "determine_trigger_type",
    "resolve_ground_truth_for_user",
    "render_spec_truth_for_user",
    "render_spec_setup_hint_for_user",
    "find_compiled_spec_for_script",
    "find_compiled_spec_for_binding",
    "build_preference_lookup",
    "get_preference_setup_topic_id",
    "get_preference_recall_setup_id",
    "build_procedural_lookup",
    "get_procedural_setup_topic_id",
    "get_procedural_recall_setup_id",
    # registry
    "TestCaseRegistry",
]
