"""
test-chain 数据模型 — re-export from core/testchain_types.py

所有定义已移至 miletalk.core.testchain_types 以消除 core → evaluation 层反转。
此文件保持 re-export 以兼容现有 import 路径。
"""
from miletalk.core.testchain_types import (  # noqa: F401
    TestCaseType,
    TestSessionRole,
    SessionTestBinding,
    TestCaseDefinition,
    TestNode,
    TestChain,
)
