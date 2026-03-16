"""
test-chain 数据模型

定义测试链的核心类型：TestCase、TestBinding、枚举。
所有 test-chain 相关模块（scheduler、pipeline、reviewer、scoring、workload）
都应从此处导入，不再直接从 core/models.py 导入。
"""
from __future__ import annotations

from enum import Enum
from typing import List, Literal, Optional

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
    lifecycle_stage: Optional[Literal["setup", "recall", "update", "implicit_recall"]] = Field(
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
    # avoidance / reasoning 等 schedule-level case 的 typed payload
    case_payload: Optional[dict] = Field(
        default=None,
        description="avoidance/reasoning 等 case 类型的结构化 payload（替代 secondary_payloads 匿名 dict）",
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
    # avoidance/reasoning 的 typed case payload（替代 secondary_payloads）
    case_payload: Optional[dict] = Field(
        default=None,
        description="avoidance/reasoning 等 case 的结构化 payload：由 planner 在调度阶段填入",
    )
    model_config = ConfigDict(extra="forbid")
