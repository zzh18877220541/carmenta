"""
test-chain 包 — 显式测试链的数据模型、topic 生命周期、binding 解析与运行时注册。

所有 test-chain 相关符号应从此包导入。
"""

from miletalk.evaluation.testchain.models import (
    TestCaseType,
    TestSessionRole,
    SessionTestBinding,
    TestCaseDefinition,
)
from miletalk.evaluation.testchain.resolver import (
    get_test_bindings,
    get_primary_test_binding,
    is_trigger_stage,
    determine_trigger_type,
    resolve_ground_truth_for_user,
    build_preference_lookup,
    get_preference_setup_topic_id,
    get_preference_recall_setup_id,
    build_procedural_lookup,
    get_procedural_setup_topic_id,
    get_procedural_recall_setup_id,
)
from miletalk.evaluation.testchain.registry import TestCaseRegistry

__all__ = [
    "TestCaseType",
    "TestSessionRole",
    "SessionTestBinding",
    "TestCaseDefinition",
    "get_test_bindings",
    "get_primary_test_binding",
    "is_trigger_stage",
    "determine_trigger_type",
    "resolve_ground_truth_for_user",
    "build_preference_lookup",
    "get_preference_setup_topic_id",
    "get_preference_recall_setup_id",
    "build_procedural_lookup",
    "get_procedural_setup_topic_id",
    "get_procedural_recall_setup_id",
    "TestCaseRegistry",
]
