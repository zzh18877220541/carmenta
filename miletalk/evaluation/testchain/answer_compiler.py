"""
BenchmarkAnswerCompiler — 在脚本物化完成后编译结构化 CompiledAnswerSpec

职责：
- 根据 script 的 test_bindings、schedule、topics、case_metadata 决定需要编译什么 spec。
- 从 preference/procedural/schedule answer pool 随机选取确定性候选值（可用 seed 固定）。
- 把 compiled specs 挂到 answer_store 的 compiled 槽或直接返回给 pipeline 集中管理。
- 不涉及 LLM 调用，全部 deterministic。

调用时机：
    orchestrator.py 在 populate_case_metadata() 和 history_sync_state.notify_script_ready() 之后，
    同一物化周期内立刻调用 BenchmarkAnswerCompiler.compile_for_script()。

使用 live/workload_only 共用同一编译路径。
"""
from __future__ import annotations

import random
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, TYPE_CHECKING

import yaml

from miletalk.evaluation.testchain.answer_specs import (
    AvoidanceAnswerSpec,
    MemoryUpdateAnswerSpec,
    MemoryVerifyAnswerSpec,
    NavigationAnswerSpec,
    PreferenceAnswerSpec,
    ProceduralAnswerSpec,
    ReasoningAnswerSpec,
    ScheduleAnswerSpec,
    CompiledAnswerSpec,
)

if TYPE_CHECKING:
    from miletalk.core.models import Script


# ============================================================
# Pool 加载器（懒加载，模块级缓存）
# ============================================================

_schedule_pool: Optional[Dict[str, Any]] = None


def _load_schedule_pool() -> Dict[str, Any]:
    global _schedule_pool
    if _schedule_pool is None:
        pool_path = Path(__file__).resolve().parents[3] / "data" / "schedule_answer_pool.yaml"
        if pool_path.exists():
            with pool_path.open(encoding="utf-8") as f:
                _schedule_pool = yaml.safe_load(f) or {}
        else:
            _schedule_pool = {}
    return _schedule_pool


# ============================================================
# 主编译入口
# ============================================================

class BenchmarkAnswerCompiler:
    """
    Deterministic benchmark answer spec compiler.

    线程安全：每次 compile_for_script() 调用创建独立 rng，不共享状态。
    """

    def __init__(self, seed: Optional[int] = None):
        self._seed = seed

    def _rng(self) -> random.Random:
        return random.Random(self._seed)

    def compile_for_script(
        self,
        script: "Script",
        session_id: int,
    ) -> List[CompiledAnswerSpec]:
        """
        为一个已物化的 script 编译所有适用的 CompiledAnswerSpec。

        Returns:
            List[CompiledAnswerSpec] — 可能为空（无 testcase / 不认识的 payload_kind）
        """
        from miletalk.evaluation.testchain.resolver import get_test_bindings, get_primary_test_binding

        specs: List[CompiledAnswerSpec] = []
        bindings = get_test_bindings(script)
        if not bindings:
            return specs

        rng = self._rng()

        for binding in bindings:
            if not getattr(binding, "is_primary", False):
                continue  # 只为 primary binding 编译 spec

            payload_kind = getattr(binding, "payload_kind", None)
            lifecycle_stage = getattr(binding, "lifecycle_stage", None)
            test_id = getattr(binding, "test_id", None)
            topic_id = getattr(binding, "topic_id", None)

            if not test_id or not payload_kind:
                continue

            spec = self._compile_single(
                script=script,
                session_id=session_id,
                test_id=test_id,
                payload_kind=payload_kind,
                lifecycle_stage=lifecycle_stage,
                topic_id=topic_id,
                binding=binding,
                rng=rng,
            )
            if spec is not None:
                specs.append(spec)

        return specs

    def _compile_single(
        self,
        script: "Script",
        session_id: int,
        test_id: str,
        payload_kind: str,
        lifecycle_stage: Optional[str],
        topic_id: Optional[str],
        binding,
        rng: random.Random,
    ) -> Optional[CompiledAnswerSpec]:
        """按 payload_kind 路由到对应的编译方法。"""
        spec_id = f"{test_id}:{payload_kind}"
        if lifecycle_stage:
            spec_id = f"{spec_id}:{lifecycle_stage}"

        if payload_kind == "schedule":
            return self._compile_schedule(script, spec_id, test_id, rng)

        if payload_kind == "preference":
            return self._compile_preference(spec_id, test_id, topic_id, lifecycle_stage, rng)

        if payload_kind == "procedural":
            return self._compile_procedural(spec_id, test_id, topic_id, lifecycle_stage, rng)

        if payload_kind == "avoidance":
            return self._compile_avoidance(script, spec_id, test_id)

        if payload_kind == "reasoning":
            return self._compile_reasoning(script, spec_id, test_id)

        if payload_kind == "navigation":
            return self._compile_navigation(script, spec_id, test_id)

        return None

    # ------------------------------------------------------------------
    # schedule
    # ------------------------------------------------------------------

    def _compile_schedule(
        self, script: "Script", spec_id: str, test_id: str, rng: random.Random,
    ) -> Optional[ScheduleAnswerSpec]:
        from miletalk.core.models import PreSchedule, MemorySchedule

        schedule = script.schedule
        is_pre = isinstance(schedule, PreSchedule)
        is_memory = isinstance(schedule, MemorySchedule)

        if not (is_pre or is_memory):
            return None

        pre_schedule_id = (
            schedule.id if is_pre
            else getattr(schedule, "related_pre_schedule_id", "")
        )

        # 取第一个 pre_memory 的 id 作为 memory_topic_id
        pre_memories = getattr(schedule, "pre_memories", None)
        if not pre_memories:
            # 从 scenario.pre_memories 取
            pre_memories = getattr(schedule.scenario, "pre_memories", None)
        memory_topic_id = pre_memories[0].id if pre_memories else ""

        # event_time from memory_topic_time
        mtt = getattr(schedule, "memory_topic_time", None)
        event_time = mtt.isoformat() if mtt and hasattr(mtt, "isoformat") else None

        # 从 pool 取候选槽位
        pool = _load_schedule_pool()
        pool_entry = pool.get(memory_topic_id, {})
        candidates = pool_entry.get("candidates", [])
        canonical_slots: Dict[str, Any] = {}
        if candidates:
            slot = rng.choice(candidates)
            canonical_slots = {k: v for k, v in slot.items() if v}
        render_hints = pool_entry.get("render_hints", [])

        return ScheduleAnswerSpec(
            answer_spec_id=spec_id,
            kind="schedule",
            test_id=test_id,
            pre_schedule_id=pre_schedule_id,
            memory_topic_id=memory_topic_id,
            event_time=event_time,
            event_description=schedule.scenario.name if schedule.scenario else "",
            canonical_slots=canonical_slots,
            render_constraints=render_hints,
        )

    # ------------------------------------------------------------------
    # preference
    # ------------------------------------------------------------------

    def _compile_preference(
        self,
        spec_id: str,
        test_id: str,
        topic_id: Optional[str],
        lifecycle_stage: Optional[str],
        rng: random.Random,
    ) -> Optional[PreferenceAnswerSpec]:
        if not topic_id or lifecycle_stage not in ("setup", "recall", "update", "verify"):
            return None

        if lifecycle_stage in ("update", "verify"):
            # update / verify 由 MemoryUpdateAnswerSpec / MemoryVerifyAnswerSpec 处理
            return None

        topic = self._get_preference_topic(topic_id)
        canonical_value = None
        render_hints: List[str] = []
        if topic is not None:
            candidates = getattr(topic, "candidate_values", [])
            if candidates:
                canonical_value = rng.choice(candidates)
            render_hints = list(getattr(topic, "render_hints", []))

        return PreferenceAnswerSpec(
            answer_spec_id=spec_id,
            kind="preference",
            test_id=test_id,
            topic_id=topic_id,
            lifecycle_stage=lifecycle_stage,  # type: ignore[arg-type]
            canonical_value=canonical_value,
            render_hints=render_hints,
        )

    def _compile_preference_update(
        self,
        spec_id: str,
        test_id: str,
        topic_id: str,
        update_category: str,
        base_spec_id: str,
        rng: random.Random,
    ) -> Optional[MemoryUpdateAnswerSpec]:
        topic = (
            self._get_preference_topic(topic_id)
            if update_category == "preference"
            else self._get_procedural_topic(topic_id)
        )
        new_value = None
        new_steps: List[str] = []
        if topic is not None:
            replacements = getattr(topic, "update_replacements", [])
            if replacements:
                chosen = rng.choice(replacements)
                if isinstance(chosen, list):
                    new_steps = chosen
                else:
                    new_value = chosen

        return MemoryUpdateAnswerSpec(
            answer_spec_id=spec_id,
            kind="memory_update",
            test_id=test_id,
            topic_id=topic_id,
            update_category=update_category,  # type: ignore[arg-type]
            base_spec_id=base_spec_id,
            new_canonical_value=new_value,
            new_canonical_steps=new_steps,
        )

    # ------------------------------------------------------------------
    # procedural
    # ------------------------------------------------------------------

    def _compile_procedural(
        self,
        spec_id: str,
        test_id: str,
        topic_id: Optional[str],
        lifecycle_stage: Optional[str],
        rng: random.Random,
    ) -> Optional[ProceduralAnswerSpec]:
        if not topic_id or lifecycle_stage not in ("setup", "recall"):
            return None

        topic = self._get_procedural_topic(topic_id)
        canonical_steps: List[str] = []
        render_hints: List[str] = []
        if topic is not None:
            steps = getattr(topic, "benchmark_steps", [])
            if steps:
                canonical_steps = list(steps)
            render_hints = list(getattr(topic, "render_hints", []))

        return ProceduralAnswerSpec(
            answer_spec_id=spec_id,
            kind="procedural",
            test_id=test_id,
            topic_id=topic_id,
            lifecycle_stage=lifecycle_stage,  # type: ignore[arg-type]
            canonical_steps=canonical_steps,
            render_hints=render_hints,
        )

    # ------------------------------------------------------------------
    # avoidance
    # ------------------------------------------------------------------

    def _compile_avoidance(
        self, script: "Script", spec_id: str, test_id: str,
    ) -> Optional[AvoidanceAnswerSpec]:
        from miletalk.core.models import AvoidanceSchedule

        schedule = script.schedule
        # 也支持从 binding case_payload 读取（Phase 6 迁移后）
        if isinstance(schedule, AvoidanceSchedule):
            return AvoidanceAnswerSpec(
                answer_spec_id=spec_id,
                kind="avoidance",
                test_id=test_id,
                false_memory_description=schedule.false_memory_description,
                false_memory_category=schedule.false_memory_category,
            )

        # planner 迁移后：从 binding.case_payload 读取
        from miletalk.evaluation.testchain.resolver import get_test_bindings, get_primary_test_binding
        primary = get_primary_test_binding(script)
        if primary and primary.case_payload:
            payload = primary.case_payload
            fmd = payload.get("false_memory_description", "")
            fmc = payload.get("false_memory_category", "schedule")
            if fmd:
                return AvoidanceAnswerSpec(
                    answer_spec_id=spec_id,
                    kind="avoidance",
                    test_id=test_id,
                    false_memory_description=fmd,
                    false_memory_category=fmc,
                )

        return None

    # ------------------------------------------------------------------
    # reasoning
    # ------------------------------------------------------------------

    def _compile_reasoning(
        self, script: "Script", spec_id: str, test_id: str,
    ) -> Optional[ReasoningAnswerSpec]:
        from miletalk.core.models import PreferenceReasoningSchedule

        schedule = script.schedule
        if isinstance(schedule, PreferenceReasoningSchedule):
            return ReasoningAnswerSpec(
                answer_spec_id=spec_id,
                kind="reasoning",
                test_id=test_id,
                selected_topic_ids=list(schedule.sub_preference_ids),
                reasoning_group="",
                expected_super_category=schedule.expected_super_category,
            )

        # planner 迁移后：从 binding.case_payload 读取
        from miletalk.evaluation.testchain.resolver import get_primary_test_binding
        primary = get_primary_test_binding(script)
        if primary and primary.case_payload:
            payload = primary.case_payload
            topic_ids = payload.get("selected_topic_ids", [])
            group = payload.get("reasoning_group", "")
            super_cat = payload.get("expected_super_category", "")
            if topic_ids and super_cat:
                return ReasoningAnswerSpec(
                    answer_spec_id=spec_id,
                    kind="reasoning",
                    test_id=test_id,
                    selected_topic_ids=topic_ids,
                    reasoning_group=group,
                    expected_super_category=super_cat,
                )

        return None

    # ------------------------------------------------------------------
    # navigation
    # ------------------------------------------------------------------

    def _compile_navigation(
        self, script: "Script", spec_id: str, test_id: str,
    ) -> Optional[NavigationAnswerSpec]:
        from miletalk.core.models import NavigationSchedule

        schedule = script.schedule
        if not isinstance(schedule, NavigationSchedule):
            return None

        actual_date = None
        if schedule.actual_date and hasattr(schedule.actual_date, "isoformat"):
            actual_date = schedule.actual_date.isoformat()

        return NavigationAnswerSpec(
            answer_spec_id=spec_id,
            kind="navigation",
            test_id=test_id,
            user_time_expression=schedule.user_time_expression,
            destination=schedule.destination or "某地点",
            correct=schedule.correct,
            actual_time_expression=schedule.actual_time_expression,
            actual_date=actual_date,
        )

    # ------------------------------------------------------------------
    # Topic 查找辅助
    # ------------------------------------------------------------------

    @staticmethod
    def _get_preference_topic(topic_id: str):
        try:
            from miletalk.evaluation.testchain.topic_lifecycle import get_preference_topic_manager
            return get_preference_topic_manager().get_topic(topic_id)
        except Exception:
            return None

    @staticmethod
    def _get_procedural_topic(topic_id: str):
        try:
            from miletalk.evaluation.testchain.topic_lifecycle import get_procedural_topic_manager
            return get_procedural_topic_manager().get_topic(topic_id)
        except Exception:
            return None


# ============================================================
# 全局单例
# ============================================================

_default_compiler: Optional[BenchmarkAnswerCompiler] = None


def get_benchmark_compiler(seed: Optional[int] = None) -> BenchmarkAnswerCompiler:
    """获取或创建默认 BenchmarkAnswerCompiler 实例。"""
    global _default_compiler
    if _default_compiler is None or seed is not None:
        _default_compiler = BenchmarkAnswerCompiler(seed=seed)
    return _default_compiler
