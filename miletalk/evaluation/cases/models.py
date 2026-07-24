"""
case 数据模型 — re-export from core/testchain_types.py

所有定义已移至 miletalk.core.testchain_types 以消除 core → evaluation 层反转。
`TestNode` / `TestChain` 是当前 canonical 契约；
旧 binding / case 类型仅作为分阶段重构期间的兼容导出保留。
"""
from miletalk.core.testchain_types import (  # noqa: F401
    TestCaseType,
    TestSessionRole,
    SessionTestBinding,
    StageTestRef,
    TestCaseDefinition,
    TestNode,
    TestChain,
)
