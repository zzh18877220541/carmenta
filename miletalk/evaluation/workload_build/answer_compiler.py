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

from collections import Counter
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


class BenchmarkTruthMissingError(RuntimeError):
    """Raised when benchmark profile build cannot find required canonical truth."""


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


def pick_schedule_canonical(
    memory_topic_id: str,
    rng: "random.Random",
) -> Dict[str, Any]:
    """从公共 schedule answer pool 选定一个 canonical slot（保留 {city} 占位符）。

    供 scheduler 在 pre/memory 配对时调用，确保 setup 与 recall 共享同一份
    canonical（同一家医院等）。**不在此填充 city**——city 填充延后到 compiler
    阶段（那里有可靠的 user_profile），避免 scheduler 依赖可能被污染的 profile。
    返回去掉模板/品牌字段后的 canonical_slots（含 {city} 占位符）。
    """
    pool = _load_schedule_pool()
    pool_entry = pool.get(memory_topic_id, {})
    candidates = pool_entry.get("candidates", [])
    if not candidates:
        return {}
    slot = rng.choice(candidates)
    return {
        k: v for k, v in slot.items()
        if v and not k.startswith("_") and k != "car_brand"
    }


# ============================================================
# 主编译入口
# ============================================================

class BenchmarkAnswerCompiler:
    """
    Deterministic benchmark answer spec compiler.

    线程安全：每次 compile_for_script() 调用创建独立 rng，不共享状态。

    优先级：
    1. benchmark_profile_id 存在时，preference/procedural 必须命中 profile truth pack
    2. benchmark_profile_id 存在时，reasoning 必须命中 profile truth pack + taxonomy
    3. 非 benchmark profile 的 live/debug 路径保留 topic fallback
    """

    def __init__(self, seed: Optional[int] = None):
        self._seed = seed

    def _rng(self) -> random.Random:
        return random.Random(self._seed)

    @staticmethod
    def _get_profile_id(user_profile: Any) -> Optional[str]:
        """从 user_profile.metadata 提取 benchmark_profile_id。"""
        if user_profile is None:
            return None
        metadata = getattr(user_profile, "metadata", None) or {}
        return metadata.get("benchmark_profile_id")

    @staticmethod
    def _get_answer_bank():
        """懒加载 BenchmarkAnswerBank，避免循环 import 和不必要的 IO。"""
        try:
            from miletalk.evaluation.benchmark.answer_bank import get_answer_bank
            return get_answer_bank()
        except Exception:
            return None

    @staticmethod
    def _raise_missing_profile_truth(
        *,
        profile_id: str,
        truth_kind: str,
        topic_id: Optional[str],
        test_id: str,
        detail: str = "",
    ) -> None:
        target = topic_id or "<unknown>"
        suffix = f" ({detail})" if detail else ""
        raise BenchmarkTruthMissingError(
            "Missing benchmark profile truth: "
            f"profile_id={profile_id}, kind={truth_kind}, topic_id={target}, test_id={test_id}{suffix}"
        )

    @classmethod
    def _resolve_profile_reasoning_truth(
        cls,
        *,
        profile_id: str,
        test_id: str,
        domain_id: str,
        label_id: str,
        evidence_ids: List[str],
    ) -> tuple[str, str]:
        if not domain_id:
            cls._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=None,
                test_id=test_id,
                detail="missing domain_id",
            )
        if not evidence_ids:
            cls._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=domain_id,
                test_id=test_id,
                detail="missing evidence_ids",
            )

        from miletalk.evaluation.benchmark.profile_truth_pack import (
            get_profile_truth_pack,
            get_reasoning_taxonomy,
        )

        truth_pack = get_profile_truth_pack()
        taxonomy = get_reasoning_taxonomy()
        reasoning_truth = truth_pack.lookup_reasoning(profile_id, domain_id)
        if reasoning_truth is None:
            cls._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=domain_id,
                test_id=test_id,
                detail="profile truth pack has no domain label",
            )

        expected_label_id = reasoning_truth.label_id
        if label_id and label_id != expected_label_id:
            cls._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=domain_id,
                test_id=test_id,
                detail=f"payload label_id={label_id} does not match truth_pack label_id={expected_label_id}",
            )

        label = taxonomy.get_label(domain_id, expected_label_id)
        if label is None:
            cls._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=domain_id,
                test_id=test_id,
                detail=f"taxonomy has no label_id={expected_label_id}",
            )

        missing_evidence = [
            evidence_id
            for evidence_id in evidence_ids
            if taxonomy.get_evidence(domain_id, expected_label_id, evidence_id) is None
        ]
        if missing_evidence:
            cls._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=domain_id,
                test_id=test_id,
                detail=f"taxonomy missing evidence_ids={missing_evidence}",
            )

        return expected_label_id, label.label_name

    @classmethod
    def _resolve_base_topic_id(
        cls,
        payload_kind: str,
        topic_id: Optional[str],
        lifecycle_stage: Optional[str],
    ) -> Optional[str]:
        """把 recall/update/verify 阶段的话题 ID 归一到 setup topic。"""
        if not topic_id:
            return None

        if lifecycle_stage == "update" and topic_id.endswith("_update"):
            return topic_id[: -len("_update")]
        if lifecycle_stage == "verify" and topic_id.endswith("_verify"):
            return topic_id[: -len("_verify")]

        if lifecycle_stage in ("recall", "implicit_recall"):
            try:
                if payload_kind == "preference":
                    from miletalk.evaluation.testchain.resolver import build_preference_lookup

                    _, recall_to_setup = build_preference_lookup()
                    return recall_to_setup.get(topic_id, topic_id)
                if payload_kind == "procedural":
                    from miletalk.evaluation.testchain.resolver import build_procedural_lookup

                    _, recall_to_setup = build_procedural_lookup()
                    return recall_to_setup.get(topic_id, topic_id)
            except Exception:
                return topic_id

        return topic_id

    @staticmethod
    def _lookup_bank_answer(bank_lookup, profile_id: Optional[str], *topic_ids: Optional[str]):
        """按顺序尝试多个 topic_id，命中第一个 canonical answer 即返回。"""
        if bank_lookup is None or not profile_id:
            return None

        seen: set[str] = set()
        for candidate in topic_ids:
            if not candidate or candidate in seen:
                continue
            seen.add(candidate)
            bank_ans = bank_lookup(profile_id, candidate)
            if bank_ans is not None:
                return bank_ans
        return None

    @staticmethod
    def _fill_city_placeholders(
        slots: Dict[str, Any],
        user_profile: Any,
    ) -> Dict[str, Any]:
        """将 slots 中字符串值的 {city} 占位符替换为 user_profile.city。

        若 user_profile 无 city 信息，则去掉占位符（替换为空串）以避免暴露模板。
        """
        city = ""
        if user_profile:
            city = getattr(user_profile, "city", None) or ""

        result: Dict[str, Any] = {}
        for k, v in slots.items():
            if isinstance(v, str) and "{city}" in v:
                result[k] = v.replace("{city}", city).strip()
            else:
                result[k] = v
        return result

    @staticmethod
    def _filter_candidates_by_profile(
        candidates: List[Dict[str, Any]],
        user_profile: Any,
    ) -> List[Dict[str, Any]]:
        """按 user_profile 过滤候选槽位组合，去除明显与 profile 冲突的候选项。

        当前支持的过滤维度：
        - car_brand: 候选项携带该字段时，要求 user_profile.car_model 包含对应品牌关键词。
          若过滤后无结果，回退至所有候选项（避免空集导致崩溃）。
        """
        if not user_profile:
            return candidates

        car_model = getattr(user_profile, "car_model", None) or ""

        filtered: List[Dict[str, Any]] = []
        for c in candidates:
            brand = c.get("car_brand", "")
            if not brand:
                filtered.append(c)
            elif brand in car_model:
                filtered.append(c)

        return filtered if filtered else candidates

    @staticmethod
    def _canonical_chain_test_id(test_id: str) -> str:
        """Strip per-stage suffixes and recover the base chain test_id."""
        for suffix in (
            ":post_update2_recall",
            ":post_update_recall",
            ":update2",
            ":update",
        ):
            if test_id.endswith(suffix):
                return test_id.removesuffix(suffix)
        return test_id

    @staticmethod
    def _linked_update_test_id(test_id: str) -> str:
        """Return the update test_id that owns the currently evaluated truth."""
        if test_id.endswith(":post_update2_recall"):
            return test_id.removesuffix(":post_update2_recall") + ":update2"
        if test_id.endswith(":post_update_recall"):
            return test_id.removesuffix(":post_update_recall") + ":update"
        return test_id

    @staticmethod
    def _build_spec_id(
        test_id: str,
        payload_kind: str,
        lifecycle_stage: Optional[str],
        *,
        topic_id: Optional[str] = None,
        disambiguate_with_topic: bool = False,
    ) -> str:
        parts = [test_id, payload_kind]
        if lifecycle_stage:
            parts.append(lifecycle_stage)
        if disambiguate_with_topic and topic_id:
            parts.append(topic_id)
        return ":".join(parts)

    @staticmethod
    def _should_disambiguate_by_topic(
        test_id: str,
        payload_kind: str,
        lifecycle_stage: Optional[str],
    ) -> bool:
        # reasoning case 的 supporting setup specs 会分散在多个 session 中单独编译，
        # 仅靠单个 script 内的重复计数不够，需要稳定地带上 topic_id。
        return (
            test_id.startswith("reasoning-")
            and payload_kind == "preference"
            and lifecycle_stage == "setup"
        )

    def compile_for_script(
        self,
        script: "Script",
        session_id: int,
        user_profile: Any = None,
    ) -> List[CompiledAnswerSpec]:
        """
        为一个已物化的 script 编译所有适用的 CompiledAnswerSpec。

        Returns:
            List[CompiledAnswerSpec] — 可能为空（无 testcase / 不认识的 payload_kind）
        """
        from miletalk.evaluation.testchain.resolver import get_test_bindings

        specs: List[CompiledAnswerSpec] = []
        bindings = get_test_bindings(script)
        if not bindings:
            return specs

        rng = self._rng()
        key_counts: Counter[tuple[str, str, Optional[str]]] = Counter()

        for binding in bindings:
            payload_kind = getattr(binding, "payload_kind", None)
            lifecycle_stage = getattr(binding, "lifecycle_stage", None)
            test_id = getattr(binding, "test_id", None)
            if not test_id or not payload_kind:
                continue
            key_counts[(test_id, payload_kind, lifecycle_stage)] += 1

        for binding in bindings:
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
                disambiguate_with_topic=(
                    key_counts[(test_id, payload_kind, lifecycle_stage)] > 1
                    or self._should_disambiguate_by_topic(test_id, payload_kind, lifecycle_stage)
                ),
                rng=rng,
                user_profile=user_profile,
            )
            if spec is not None:
                # 把精确 spec ID 回填到 binding，供 replay 精确定位。
                try:
                    binding.answer_spec_id = spec.answer_spec_id
                except Exception:
                    pass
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
        disambiguate_with_topic: bool,
        rng: random.Random,
        user_profile: Any = None,
    ) -> Optional[CompiledAnswerSpec]:
        """按 payload_kind 路由到对应的编译方法。"""
        spec_id = self._build_spec_id(
            test_id=test_id,
            payload_kind=payload_kind,
            lifecycle_stage=lifecycle_stage,
            topic_id=topic_id,
            disambiguate_with_topic=disambiguate_with_topic,
        )
        canonical_test_id = self._canonical_chain_test_id(test_id)
        linked_update_test_id = self._linked_update_test_id(test_id)

        profile_id = self._get_profile_id(user_profile)
        bank = self._get_answer_bank() if profile_id else None

        if payload_kind == "schedule":
            return self._compile_schedule(
                script, spec_id, test_id, rng,
                user_profile=user_profile, profile_id=profile_id, bank=bank,
            )

        if payload_kind == "preference":
            if lifecycle_stage in ("update",):
                return self._compile_preference_update(
                    spec_id, test_id, topic_id,
                    update_category="preference",
                    base_spec_id=f"{canonical_test_id}:preference:setup",
                    rng=rng, profile_id=profile_id, bank=bank,
                )
            if lifecycle_stage in ("verify",):
                return self._compile_memory_verify(
                    spec_id, test_id, topic_id,
                    update_category="preference",
                    base_spec_id=f"{canonical_test_id}:preference:setup",
                    update_spec_id=f"{linked_update_test_id}:preference:update",
                    binding=binding,
                )
            return self._compile_preference(
                spec_id, test_id, topic_id, lifecycle_stage, rng,
                profile_id=profile_id, bank=bank,
                binding=binding,
            )

        if payload_kind == "procedural":
            if lifecycle_stage in ("update",):
                return self._compile_preference_update(
                    spec_id, test_id, topic_id,
                    update_category="procedural",
                    base_spec_id=f"{canonical_test_id}:procedural:setup",
                    rng=rng, profile_id=profile_id, bank=bank,
                )
            if lifecycle_stage in ("verify",):
                return self._compile_memory_verify(
                    spec_id, test_id, topic_id,
                    update_category="procedural",
                    base_spec_id=f"{canonical_test_id}:procedural:setup",
                    update_spec_id=f"{linked_update_test_id}:procedural:update",
                    binding=binding,
                )
            return self._compile_procedural(
                spec_id, test_id, topic_id, lifecycle_stage, rng,
                profile_id=profile_id, bank=bank,
            )

        if payload_kind == "avoidance":
            return self._compile_avoidance(script, spec_id, test_id, binding=binding)

        if payload_kind == "reasoning":
            return self._compile_reasoning(
                script,
                spec_id,
                test_id,
                binding=binding,
                profile_id=profile_id,
            )

        if payload_kind == "navigation":
            return self._compile_navigation(script, spec_id, test_id)

        return None

    # ------------------------------------------------------------------
    # schedule
    # ------------------------------------------------------------------

    def _compile_schedule(
        self, script: "Script", spec_id: str, test_id: str, rng: random.Random,
        user_profile: Any = None,
        profile_id: Optional[str] = None,
        bank=None,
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
            pre_memories = getattr(schedule.scenario, "pre_memories", None)
        memory_topic_id = pre_memories[0].id if pre_memories else ""

        # event_time from memory_topic_time
        mtt = getattr(schedule, "memory_topic_time", None)
        event_time = mtt.isoformat() if mtt and hasattr(mtt, "isoformat") else None

        canonical_slots: Dict[str, Any] = {}
        render_hints: List[str] = []

        # 0. 优先读 scheduler 在配对时写入的统一 canonical（setup/recall 共享同一家医院）
        ctx = getattr(schedule, "template_context", None) or {}
        shared_slots = ctx.get("schedule_canonical_slots")
        if shared_slots:
            pool_entry = _load_schedule_pool().get(memory_topic_id, {})
            filled_slots = self._fill_city_placeholders(dict(shared_slots), user_profile)
            return ScheduleAnswerSpec(
                answer_spec_id=spec_id,
                kind="schedule",
                test_id=test_id,
                pre_schedule_id=pre_schedule_id,
                memory_topic_id=memory_topic_id,
                event_time=event_time,
                event_description=schedule.scenario.name if schedule.scenario else "",
                canonical_slots=filled_slots,
                render_constraints=list(pool_entry.get("render_hints", [])),
            )

        # 1. 优先查 benchmark answer bank override
        if bank and profile_id and memory_topic_id:
            override = bank.lookup_schedule_override(profile_id, memory_topic_id)
            if override is not None:
                if override.mode == "replace":
                    canonical_slots = dict(override.canonical_slots)
                    render_hints = list(override.render_hints)
                    canonical_slots = self._fill_city_placeholders(canonical_slots, user_profile)
                elif override.mode == "merge":
                    # merge: 先从 pool 选一个候选，再用 override.canonical_slots 覆盖
                    pool = _load_schedule_pool()
                    pool_entry = pool.get(memory_topic_id, {})
                    candidates = pool_entry.get("candidates", [])
                    candidates = self._filter_candidates_by_profile(candidates, user_profile)
                    if candidates:
                        slot = rng.choice(candidates)
                        canonical_slots = {
                            k: v for k, v in slot.items()
                            if v and not k.startswith("_") and k != "car_brand"
                        }
                    canonical_slots.update(override.canonical_slots)
                    canonical_slots = self._fill_city_placeholders(canonical_slots, user_profile)
                    render_hints = list(override.render_hints) or pool_entry.get("render_hints", [])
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

        # 2. fallback: 公共 schedule_answer_pool
        pool = _load_schedule_pool()
        pool_entry = pool.get(memory_topic_id, {})
        candidates = pool_entry.get("candidates", [])
        candidates = self._filter_candidates_by_profile(candidates, user_profile)
        if candidates:
            slot = rng.choice(candidates)
            canonical_slots = {
                k: v for k, v in slot.items()
                if v and not k.startswith("_") and k != "car_brand"
            }
            canonical_slots = self._fill_city_placeholders(canonical_slots, user_profile)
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
        profile_id: Optional[str] = None,
        bank=None,
        binding=None,
    ) -> Optional[PreferenceAnswerSpec]:
        if not topic_id or lifecycle_stage not in ("setup", "recall"):
            return None
        resolved_topic_id = self._resolve_base_topic_id("preference", topic_id, lifecycle_stage) or topic_id

        canonical_value = None
        render_hints: List[str] = []

        # reasoning evidence setup：优先直接消费 binding.case_payload 中冻结的 clue。
        payload = getattr(binding, "case_payload", None) or {}
        evidence_id = payload.get("reasoning_evidence_id")
        evidence_value = payload.get("reasoning_evidence_value")
        if lifecycle_stage == "setup" and (evidence_id or evidence_value):
            if profile_id:
                domain_id = payload.get("reasoning_domain_id", "")
                label_id = payload.get("reasoning_label_id", "")
                resolved_label_id, _ = self._resolve_profile_reasoning_truth(
                    profile_id=profile_id,
                    test_id=test_id,
                    domain_id=domain_id,
                    label_id=label_id,
                    evidence_ids=[evidence_id] if evidence_id else [],
                )
                from miletalk.evaluation.benchmark.profile_truth_pack import get_reasoning_taxonomy

                evidence = get_reasoning_taxonomy().get_evidence(
                    domain_id,
                    resolved_label_id,
                    evidence_id,
                )
                if evidence is None:
                    self._raise_missing_profile_truth(
                        profile_id=profile_id,
                        truth_kind="reasoning",
                        topic_id=domain_id,
                        test_id=test_id,
                        detail=f"taxonomy missing evidence_id={evidence_id}",
                    )
                canonical_value = evidence.canonical_value
                render_hints = list(evidence.render_hints)
            elif evidence_value:
                canonical_value = evidence_value
                render_hints = list(payload.get("reasoning_render_hints", []))
            else:
                return None
            return PreferenceAnswerSpec(
                answer_spec_id=spec_id,
                kind="preference",
                test_id=test_id,
                topic_id=resolved_topic_id,
                lifecycle_stage=lifecycle_stage,  # type: ignore[arg-type]
                canonical_value=canonical_value,
                render_hints=render_hints,
            )

        # 1. benchmark profile 模式必须命中 profile truth pack
        if profile_id:
            if bank is None:
                self._raise_missing_profile_truth(
                    profile_id=profile_id,
                    truth_kind="preference",
                    topic_id=resolved_topic_id,
                    test_id=test_id,
                    detail="answer bank unavailable",
                )
            bank_ans = self._lookup_bank_answer(
                bank.lookup_preference,
                profile_id,
                topic_id,
                resolved_topic_id,
            )
            if bank_ans is not None:
                canonical_value = bank_ans.canonical_value
                if not canonical_value:
                    self._raise_missing_profile_truth(
                        profile_id=profile_id,
                        truth_kind="preference",
                        topic_id=resolved_topic_id,
                        test_id=test_id,
                        detail="profile truth entry has no canonical_value",
                    )
                render_hints = list(bank_ans.render_hints)
                return PreferenceAnswerSpec(
                    answer_spec_id=spec_id,
                    kind="preference",
                    test_id=test_id,
                    topic_id=resolved_topic_id,
                    lifecycle_stage=lifecycle_stage,  # type: ignore[arg-type]
                    canonical_value=canonical_value,
                    render_hints=render_hints,
                )

            self._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="preference",
                topic_id=resolved_topic_id,
                test_id=test_id,
            )

        # 2. fallback: topic.candidate_values
        topic = self._get_preference_topic(resolved_topic_id)
        if topic is not None:
            candidates = getattr(topic, "candidate_values", [])
            if candidates:
                canonical_value = rng.choice(candidates)
            render_hints = list(getattr(topic, "render_hints", []))

        return PreferenceAnswerSpec(
            answer_spec_id=spec_id,
            kind="preference",
            test_id=test_id,
            topic_id=resolved_topic_id,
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
        profile_id: Optional[str] = None,
        bank=None,
    ) -> Optional[MemoryUpdateAnswerSpec]:
        resolved_topic_id = self._resolve_base_topic_id(update_category, topic_id, "update") or topic_id
        new_value = None
        new_steps: List[str] = []

        # 1. benchmark profile 模式必须命中 profile truth pack 的 update_replacements
        if profile_id:
            if bank is None:
                self._raise_missing_profile_truth(
                    profile_id=profile_id,
                    truth_kind=f"{update_category}_update",
                    topic_id=resolved_topic_id,
                    test_id=test_id,
                    detail="answer bank unavailable",
                )
            if update_category == "preference":
                bank_ans = self._lookup_bank_answer(
                    bank.lookup_preference,
                    profile_id,
                    topic_id,
                    resolved_topic_id,
                )
                if bank_ans is not None and bank_ans.update_replacements:
                    new_value = rng.choice(bank_ans.update_replacements)
                    return MemoryUpdateAnswerSpec(
                        answer_spec_id=spec_id,
                        kind="memory_update",
                        test_id=test_id,
                        topic_id=resolved_topic_id,
                        update_category=update_category,  # type: ignore[arg-type]
                        base_spec_id=base_spec_id,
                        new_canonical_value=new_value,
                        new_canonical_steps=[],
                    )
                self._raise_missing_profile_truth(
                    profile_id=profile_id,
                    truth_kind="preference_update",
                    topic_id=resolved_topic_id,
                    test_id=test_id,
                    detail=(
                        "no profile truth entry"
                        if bank_ans is None
                        else "profile truth entry has no update_replacements"
                    ),
                )
            else:
                bank_ans = self._lookup_bank_answer(
                    bank.lookup_procedural,
                    profile_id,
                    topic_id,
                    resolved_topic_id,
                )
                if bank_ans is not None and bank_ans.update_replacements:
                    new_steps = rng.choice(bank_ans.update_replacements)
                    return MemoryUpdateAnswerSpec(
                        answer_spec_id=spec_id,
                        kind="memory_update",
                        test_id=test_id,
                        topic_id=resolved_topic_id,
                        update_category=update_category,  # type: ignore[arg-type]
                        base_spec_id=base_spec_id,
                        new_canonical_value=None,
                        new_canonical_steps=new_steps,
                    )
                self._raise_missing_profile_truth(
                    profile_id=profile_id,
                    truth_kind="procedural_update",
                    topic_id=resolved_topic_id,
                    test_id=test_id,
                    detail=(
                        "no profile truth entry"
                        if bank_ans is None
                        else "profile truth entry has no update_replacements"
                    ),
                )

        # 2. fallback: topic.update_replacements
        topic = (
            self._get_preference_topic(resolved_topic_id)
            if update_category == "preference"
            else self._get_procedural_topic(resolved_topic_id)
        )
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
            topic_id=resolved_topic_id,
            update_category=update_category,  # type: ignore[arg-type]
            base_spec_id=base_spec_id,
            new_canonical_value=new_value,
            new_canonical_steps=new_steps,
        )

    def _compile_memory_verify(
        self,
        spec_id: str,
        test_id: str,
        topic_id: Optional[str],
        update_category: str,
        base_spec_id: str,
        update_spec_id: str,
        binding=None,
    ) -> Optional[MemoryVerifyAnswerSpec]:
        """编译 verify spec，持有 base/update spec 引用和 verify_mode。"""
        verify_mode = "u1"
        if binding is not None:
            verify_mode = getattr(binding, "verify_mode", None) or "u1"
        resolved_topic_id = self._resolve_base_topic_id(update_category, topic_id, "verify") or (topic_id or "")
        return MemoryVerifyAnswerSpec(
            answer_spec_id=spec_id,
            kind="memory_verify",
            test_id=test_id,
            topic_id=resolved_topic_id,
            update_category=update_category,  # type: ignore[arg-type]
            base_spec_id=base_spec_id,
            update_spec_id=update_spec_id,
            verify_mode=verify_mode,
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
        profile_id: Optional[str] = None,
        bank=None,
    ) -> Optional[ProceduralAnswerSpec]:
        if not topic_id or lifecycle_stage not in ("setup", "recall", "implicit_recall"):
            return None
        spec_lifecycle_stage = "recall" if lifecycle_stage == "implicit_recall" else lifecycle_stage
        resolved_topic_id = self._resolve_base_topic_id("procedural", topic_id, lifecycle_stage) or topic_id

        canonical_steps: List[str] = []
        render_hints: List[str] = []

        # 1. benchmark profile 模式必须命中 profile truth pack
        if profile_id:
            if bank is None:
                self._raise_missing_profile_truth(
                    profile_id=profile_id,
                    truth_kind="procedural",
                    topic_id=resolved_topic_id,
                    test_id=test_id,
                    detail="answer bank unavailable",
                )
            bank_ans = self._lookup_bank_answer(
                bank.lookup_procedural,
                profile_id,
                topic_id,
                resolved_topic_id,
            )
            if bank_ans is not None:
                canonical_steps = list(bank_ans.canonical_steps)
                render_hints = list(bank_ans.render_hints)
                if not canonical_steps:
                    self._raise_missing_profile_truth(
                        profile_id=profile_id,
                        truth_kind="procedural",
                        topic_id=resolved_topic_id,
                        test_id=test_id,
                        detail="profile truth entry has no canonical_steps",
                    )
                return ProceduralAnswerSpec(
                    answer_spec_id=spec_id,
                    kind="procedural",
                    test_id=test_id,
                    topic_id=resolved_topic_id,
                    lifecycle_stage=spec_lifecycle_stage,  # type: ignore[arg-type]
                    canonical_steps=canonical_steps,
                    render_hints=render_hints,
                )

            self._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="procedural",
                topic_id=resolved_topic_id,
                test_id=test_id,
            )

        # 2. fallback: topic.benchmark_steps
        topic = self._get_procedural_topic(resolved_topic_id)
        if topic is not None:
            steps = getattr(topic, "benchmark_steps", [])
            if steps:
                canonical_steps = list(steps)
            render_hints = list(getattr(topic, "render_hints", []))

        return ProceduralAnswerSpec(
            answer_spec_id=spec_id,
            kind="procedural",
            test_id=test_id,
            topic_id=resolved_topic_id,
            lifecycle_stage=spec_lifecycle_stage,  # type: ignore[arg-type]
            canonical_steps=canonical_steps,
            render_hints=render_hints,
        )

    # ------------------------------------------------------------------
    # avoidance
    # ------------------------------------------------------------------

    def _compile_avoidance(
        self, script: "Script", spec_id: str, test_id: str, binding=None,
    ) -> Optional[AvoidanceAnswerSpec]:
        from miletalk.evaluation.testchain.resolver import get_primary_test_binding
        payload = getattr(binding, "case_payload", None)
        if payload is None:
            primary = get_primary_test_binding(script)
            payload = getattr(primary, "case_payload", None) if primary else None
        if payload:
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
        self,
        script: "Script",
        spec_id: str,
        test_id: str,
        binding=None,
        profile_id: Optional[str] = None,
    ) -> Optional[ReasoningAnswerSpec]:
        from miletalk.evaluation.testchain.resolver import get_primary_test_binding
        payload = getattr(binding, "case_payload", None)
        if payload is None:
            primary = get_primary_test_binding(script)
            payload = getattr(primary, "case_payload", None) if primary else None
        if payload:
            evidence_ids = payload.get("evidence_ids") or payload.get("selected_topic_ids", [])
            label_id = payload.get("label_id", "")
            label_name = payload.get("label_name") or payload.get("expected_super_category", "")
            if profile_id:
                label_id, label_name = self._resolve_profile_reasoning_truth(
                    profile_id=profile_id,
                    test_id=test_id,
                    domain_id=payload.get("domain_id", ""),
                    label_id=label_id,
                    evidence_ids=evidence_ids,
                )
            if evidence_ids and label_name:
                evidence_spec_ids = [
                    self._build_spec_id(
                        test_id=test_id,
                        payload_kind="preference",
                        lifecycle_stage="setup",
                        topic_id=evidence_id,
                        disambiguate_with_topic=True,
                    )
                    for evidence_id in evidence_ids
                ]
                return ReasoningAnswerSpec(
                    answer_spec_id=spec_id,
                    kind="reasoning",
                    test_id=test_id,
                    domain_id=payload.get("domain_id", ""),
                    domain_name=payload.get("domain_name", ""),
                    label_id=label_id,
                    label_name=label_name,
                    evidence_ids=evidence_ids,
                    evidence_spec_ids=evidence_spec_ids,
                    # 兼容旧渲染和旧 workload。
                    selected_topic_ids=evidence_ids,
                    reasoning_group=payload.get("reasoning_group", payload.get("domain_id", "")),
                    expected_super_category=label_name,
                    sub_spec_ids=evidence_spec_ids,
                )

        if profile_id:
            self._raise_missing_profile_truth(
                profile_id=profile_id,
                truth_kind="reasoning",
                topic_id=None,
                test_id=test_id,
                detail="missing reasoning payload",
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
