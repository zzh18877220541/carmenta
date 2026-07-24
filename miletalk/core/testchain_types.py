"""
test-chain 基础类型 — 位于 core 层以消除 core → evaluation 的层反转。

V2 canonical contract 是 `TestNode` / `TestChain`。
`SessionTestBinding` / `TestCaseDefinition` 仅作为分阶段重构期间的兼容壳保留，
后续阶段删除；新逻辑不要再扩展到这些旧类型上。
"""
from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class TestCaseType(str, Enum):
    __test__ = False
    SCHEDULE_RECALL = "schedule_recall"
    PREFERENCE_RECALL = "preference_recall"
    PROCEDURAL_RECALL_EXPLICIT = "procedural_recall_explicit"
    PROCEDURAL_RECALL_IMPLICIT = "procedural_recall_implicit"
    PREFERENCE_UPDATE = "preference_update"
    PROCEDURAL_UPDATE = "procedural_update"
    AVOIDANCE = "avoidance"
    REASONING = "reasoning"
    NAVIGATION_RECALL = "navigation_recall"


# ---------------------------------------------------------------------------
# 兼容类型：旧 test-binding 模型（Phase 4 删除目标）
# ---------------------------------------------------------------------------

class TestSessionRole(str, Enum):
    __test__ = False
    SETUP = "setup"
    GAP = "gap"
    TRIGGER = "trigger"
    VERIFY = "verify"
    SUPPORTING = "supporting"


class SessionTestBinding(BaseModel):
    __test__ = False
    test_id: str = Field(description="显式 test case 标识")
    role: TestSessionRole = Field(description="当前 session 在测试链中的角色")
    is_primary: bool = Field(default=False, description="当前 session 是否承载该 test 的主触发")
    topic_id: Optional[str] = Field(default=None, description="关联 topic ID（若有）")
    payload_kind: Optional[str] = Field(default=None, description="附加 payload 类型，如 preference/procedural/schedule/avoidance/reasoning/navigation")
    lifecycle_stage: Optional[
        Literal["setup", "recall", "update", "implicit_recall", "verify"]
    ] = Field(
        default=None,
        description="若该绑定代表 topic lifecycle payload，则记录当前 session 对应的阶段",
    )
    trigger_mode: Optional[Literal["explicit", "implicit"]] = Field(
        default=None,
        description="程序性 recall 触发模式（仅 procedural recall 有效）",
    )
    answer_spec_id: Optional[str] = Field(
        default=None,
        description="关联的 CompiledAnswerSpec.answer_spec_id（benchmark 模式下由 compiler 填入）",
    )
    case_payload: Optional[dict] = Field(
        default=None,
        description="avoidance/reasoning 等 case 类型的结构化 payload（替代 secondary_payloads 匿名 dict）",
    )
    model_config = ConfigDict(extra="forbid")


class StageTestRef(BaseModel):
    """Stage/Turn 级测试引用。

    只携带定位字段，避免把 case_payload / expected_action 等评分内部数据
    泄漏进 user-sim 或 director 可见的 Script payload。
    """

    __test__ = False
    test_id: str = Field(description="显式 test case 标识")
    role: TestSessionRole = Field(description="当前 stage/turn 在测试链中的角色")
    is_primary: bool = Field(default=False, description="当前 stage/turn 是否承载该 test 的主触发")
    topic_id: Optional[str] = Field(default=None, description="关联 topic ID（若有）")
    payload_kind: Optional[str] = Field(default=None, description="payload 类型，如 preference/procedural/schedule")
    lifecycle_stage: Optional[
        Literal["setup", "recall", "update", "implicit_recall", "verify"]
    ] = Field(default=None, description="topic lifecycle 阶段")
    trigger_mode: Optional[Literal["explicit", "implicit"]] = Field(
        default=None,
        description="程序性 recall 触发模式（仅 procedural recall 有效）",
    )
    answer_spec_id: Optional[str] = Field(
        default=None,
        description="关联的 CompiledAnswerSpec.answer_spec_id",
    )
    model_config = ConfigDict(extra="forbid")


class TestCaseDefinition(BaseModel):
    __test__ = False
    test_id: str = Field(description="测试链唯一标识")
    primary_case_type: str = Field(description="主测试类型，如 schedule_recall / preference_recall")
    trigger_session_id: Optional[int] = Field(default=None, description="主触发 session ID")
    supporting_session_ids: List[int] = Field(default_factory=list, description="支持/埋点 session IDs")
    topic_refs: List[str] = Field(default_factory=list, description="关联的 topic/setup IDs")
    verify_mode: Optional[str] = Field(default=None, description="验证模式，如 u1/u2/u3")
    secondary_payloads: List[dict] = Field(default_factory=list, description="附加 payload 列表（迁移兼容字段，新功能请改用 answer_spec_ids）")
    answer_spec_ids: List[str] = Field(
        default_factory=list,
        description="关联的 CompiledAnswerSpec ID 列表（benchmark 模式下由 compiler 填入）",
    )
    case_payload: Optional[dict] = Field(
        default=None,
        description="avoidance/reasoning 等 case 的结构化 payload：由 planner 在调度阶段填入",
    )
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------------------
# 新模型：TestNode / TestChain（指针式测试链，一链一评分维度）
# ---------------------------------------------------------------------------

class TestNode(BaseModel):
    """测试链中一个有意义的节点——指向某个 session 中的某个 topic。"""
    __test__ = False
    session_id: int
    topic_id: str
    stage: Literal["setup", "recall", "update", "implicit_recall", "verify"]
    answer_spec_id: Optional[str] = Field(
        default=None,
        description="需要评估的节点才有（recall/update/verify 阶段）",
    )
    model_config = ConfigDict(extra="forbid")


class TestChain(BaseModel):
    """一条完整的测试链——nodes 有序排列即为链条，不记录 gap。

    关键规则：
    1. 每条 TestChain 的 case_type 精确对应一个评分统计键，
       不在一条链里混合 explicit 和 implicit。
    2. 时序约束（Allocator 负责强制）：所有 first-round recall 节点
       的 session_id 必须 < 同 topic 的 update 节点 session_id。
    """
    __test__ = False
    test_id: str
    case_type: TestCaseType = Field(description="直接作为评分分类键")
    nodes: List[TestNode]
    model_config = ConfigDict(extra="forbid")
