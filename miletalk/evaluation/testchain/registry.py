"""
test-chain 运行时注册中心

在 pipeline 执行过程中收集、注册和维护 TestCaseDefinition。
从 EvaluationPipeline 中提取，使 pipeline 不再直接管理 test case 字典。
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from miletalk.evaluation.testchain.models import TestCaseDefinition
from miletalk.evaluation.testchain.resolver import get_test_bindings, get_primary_test_binding

if TYPE_CHECKING:
    from miletalk.core.models import Script, Session

_logger = logging.getLogger(__name__)


def _pipeline_log_safe(msg: str) -> None:
    """安全 log，不依赖 pipeline helpers 以避免循环导入。"""
    _logger.debug(msg)


class TestCaseRegistry:
    """运行时 test case 注册表。"""

    def __init__(self) -> None:
        self._cases: Dict[str, TestCaseDefinition] = {}

    @property
    def cases(self) -> Dict[str, TestCaseDefinition]:
        return self._cases

    def as_list(self) -> List[TestCaseDefinition]:
        return list(self._cases.values())

    # ------------------------------------------------------------------
    # 推断
    # ------------------------------------------------------------------

    @staticmethod
    def infer_case_type_from_binding(binding) -> Optional[str]:
        if binding is None:
            return None
        payload_kind = getattr(binding, "payload_kind", None)
        lifecycle_stage = getattr(binding, "lifecycle_stage", None)
        if payload_kind == "schedule":
            return "schedule_recall"
        if payload_kind == "preference":
            if lifecycle_stage in ("update", "verify"):
                return "preference_update"
            if lifecycle_stage == "recall":
                return "preference_recall"
        if payload_kind == "procedural":
            if lifecycle_stage in ("update", "verify"):
                return "procedural_update"
            if lifecycle_stage == "recall":
                return "procedural_recall"
        if payload_kind == "avoidance":
            return "avoidance"
        if payload_kind == "reasoning":
            return "reasoning"
        if payload_kind == "navigation":
            return "navigation_recall"
        return None

    # ------------------------------------------------------------------
    # 注册
    # ------------------------------------------------------------------

    def register_script(
        self,
        script: "Script",
        session_id: int,
        scheduler_cases: Optional[Dict[str, TestCaseDefinition]] = None,
    ) -> None:
        """从 Script 的 bindings 注册/更新 test case 定义。"""
        if not script:
            return

        bindings = get_test_bindings(script)
        if not bindings:
            return

        scheduler_cases = scheduler_cases or {}
        for binding in bindings:
            test_id = getattr(binding, "test_id", None)
            if not test_id:
                continue

            test_case = self._cases.get(test_id)
            if test_case is None:
                inferred = self.infer_case_type_from_binding(binding)
                if test_id in scheduler_cases:
                    test_case = scheduler_cases[test_id].model_copy(deep=True)
                elif inferred:
                    test_case = TestCaseDefinition(
                        test_id=test_id,
                        primary_case_type=inferred,
                    )
                else:
                    # 没有 scheduler case 且当前 binding 无法单独推断类型（如 setup/gap）。
                    # 仍创建一个占位 case（type 留空待 primary binding 后续更新），
                    # 这样 supporting_session_ids 不会因为 setup 先注册而丢失。
                    _pipeline_log_safe(
                        f"[TestRegistry] test_id={test_id} 暂无 scheduler case，创建占位定义（type 待更新）",
                    )
                    test_case = TestCaseDefinition(
                        test_id=test_id,
                        primary_case_type="",
                    )
                self._cases[test_id] = test_case
            else:
                inferred = self.infer_case_type_from_binding(binding)
                if inferred and (
                    getattr(binding, "is_primary", False)
                    or not test_case.primary_case_type  # 更新占位空 type
                    or test_case.primary_case_type == "schedule_recall"
                ):
                    test_case.primary_case_type = inferred

            topic_id = getattr(binding, "topic_id", None)
            if topic_id and topic_id not in test_case.topic_refs:
                test_case.topic_refs.append(topic_id)

            if getattr(binding, "is_primary", False):
                test_case.trigger_session_id = session_id
            elif session_id not in test_case.supporting_session_ids:
                test_case.supporting_session_ids.append(session_id)

        primary_binding = get_primary_test_binding(script)
        case_metadata_items = list(getattr(script, "case_metadata_items", []) or [])
        if case_metadata_items:
            for item in case_metadata_items:
                if not item.case_id:
                    continue
                test_case = self._cases.get(item.case_id)
                if test_case is None:
                    continue
                item.primary_case_type = test_case.primary_case_type
                item.supporting_session_ids = list(test_case.supporting_session_ids)
            if script.case_metadata is not None:
                first = case_metadata_items[0]
                script.case_metadata.case_id = first.case_id
                script.case_metadata.primary_case_type = first.primary_case_type
                script.case_metadata.supporting_session_ids = list(first.supporting_session_ids)
            return

        if primary_binding is None or script.case_metadata is None:
            return

        primary_test = self._cases.get(primary_binding.test_id)
        if primary_test is None:
            return

        script.case_metadata.case_id = primary_test.test_id
        script.case_metadata.primary_case_type = primary_test.primary_case_type
        script.case_metadata.supporting_session_ids = list(primary_test.supporting_session_ids)

    def register_session(self, session: "Session") -> None:
        """注册 session 的 test bindings（代理到 register_script）。"""
        if not session.script:
            return
        self.register_script(session.script, session.id)

    # ------------------------------------------------------------------
    # 序列化 / 恢复
    # ------------------------------------------------------------------

    def restore_from_dicts(self, test_case_dicts: List[dict]) -> None:
        """从 checkpoint / workload 的 dict 列表恢复。"""
        self._cases = {
            tc["test_id"]: TestCaseDefinition.model_validate(tc)
            for tc in test_case_dicts
            if isinstance(tc, dict) and tc.get("test_id")
        }

    def restore_from_models(self, test_cases: List[TestCaseDefinition]) -> None:
        """从 workload bundle 的 model 列表恢复。"""
        self._cases = {
            tc.test_id: tc.model_copy(deep=True)
            for tc in test_cases
        }
