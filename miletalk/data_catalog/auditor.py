"""
data_catalog/auditor.py
BenchmarkAuditor — 合并 hard validation 和 coverage report 的一次性审计组件。

用法（build 阶段）：
    from miletalk.data_catalog.auditor import BenchmarkAuditor

    auditor = BenchmarkAuditor()
    report = auditor.audit(bundle)

    if report.passed:
        bundle.metadata.auditor_summary = report.model_dump()
        bundle.save(output_path)
    else:
        for err in report.validation_errors:
            print(f"[FAIL] {err.rule}: {err.message}")

也可对一组 bundles 做 suite-level 统计：
    suite_report = auditor.audit_suite(bundles)
"""
from __future__ import annotations

from collections import Counter
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from miletalk.data_catalog.schemas import (
    AuditorReport,
    CoverageReport,
    CoverageTargets,
    ValidationError,
)
from miletalk.data_catalog.profiles import get_benchmark_profile
from miletalk.evaluation.cases.answer_specs import (
    CompiledAnswerSpec,
    deserialize_answer_specs,
    PreferenceAnswerSpec,
    ProceduralAnswerSpec,
    ScheduleAnswerSpec,
    MemoryUpdateAnswerSpec,
    MemoryVerifyAnswerSpec,
    AvoidanceAnswerSpec,
    ReasoningAnswerSpec,
    NavigationAnswerSpec,
)
from miletalk.data_catalog.avoidance import (
    collect_workload_truth_texts,
    false_memory_from_payload,
    find_false_memory_conflicts,
)

logger = logging.getLogger(__name__)

_COVERAGE_TARGETS_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "benchmark" / "coverage_targets.yaml"
)


def _load_coverage_targets() -> CoverageTargets:
    import yaml
    if not _COVERAGE_TARGETS_PATH.exists():
        logger.warning("[BenchmarkAuditor] coverage_targets.yaml not found, using empty targets")
        return CoverageTargets()
    with _COVERAGE_TARGETS_PATH.open(encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return CoverageTargets.model_validate(raw)


class BenchmarkAuditor:
    """
    Hard validation + coverage report，单次 audit() 调用完成两项任务。
    """

    def __init__(self, coverage_targets: Optional[CoverageTargets] = None):
        self._targets = coverage_targets or _load_coverage_targets()

    # ============================================================
    # Public API
    # ============================================================

    def audit(self, bundle) -> AuditorReport:
        """
        审计单个 WorkloadBundle。

        Args:
            bundle: WorkloadBundle 对象

        Returns:
            AuditorReport，passed=True 表示所有 hard validation 通过。
        """
        errors: List[ValidationError] = []

        # 获取 profile
        profile_id = bundle.metadata.benchmark_profile_id
        benchmark_profile = get_benchmark_profile(profile_id) if profile_id else None

        # 反序列化 answer_specs
        specs: List[CompiledAnswerSpec] = []
        if bundle.answer_specs:
            try:
                specs = list(deserialize_answer_specs(bundle.answer_specs))
            except Exception as e:
                errors.append(ValidationError(
                    rule="answer_specs_deserialize",
                    message=f"answer_specs 反序列化失败: {e}",
                ))

        # ------ Hard Validation ------
        errors.extend(self._validate_profile(bundle, benchmark_profile, profile_id))
        errors.extend(self._validate_specs(specs, bundle))
        errors.extend(self._validate_stage_test_refs(bundle))
        errors.extend(self._validate_topic_requires(specs, benchmark_profile))
        errors.extend(self._validate_update_verify_chain(specs))
        errors.extend(self._validate_avoidance_false_memories(specs, bundle))

        # ------ Coverage Report ------
        coverage = self._build_coverage(bundle, specs)

        # 检查 coverage targets
        target_gaps = self._check_coverage_targets(coverage)
        coverage.target_gaps = target_gaps

        passed = len(errors) == 0
        return AuditorReport(
            passed=passed,
            profile_id=profile_id,
            validation_errors=errors,
            coverage=coverage,
        )

    def audit_suite(self, bundles: list) -> Dict[str, Any]:
        """
        审计一批 WorkloadBundle（suite-level 统计）。

        Returns:
            {
              "total": N,
              "passed": N,
              "failed": N,
              "profile_dimension_coverage": {...},
              "reports": [AuditorReport, ...],
            }
        """
        reports = [self.audit(b) for b in bundles]
        passed_count = sum(1 for r in reports if r.passed)

        # 汇总 profile dimension 覆盖
        profile_dim_coverage: Dict[str, int] = {}
        for b, r in zip(bundles, reports):
            profile_id = b.metadata.benchmark_profile_id
            if profile_id:
                bp = get_benchmark_profile(profile_id)
                if bp:
                    for tag in bp.tags:
                        profile_dim_coverage[tag] = profile_dim_coverage.get(tag, 0) + 1

        # 检查 suite-level profile_dimension_targets
        dim_gaps = {}
        for dim, required in self._targets.profile_dimension_targets.items():
            actual = profile_dim_coverage.get(dim, 0)
            if actual < required:
                dim_gaps[dim] = {"required": required, "actual": actual}

        return {
            "total": len(bundles),
            "passed": passed_count,
            "failed": len(bundles) - passed_count,
            "profile_dimension_coverage": profile_dim_coverage,
            "profile_dimension_gaps": dim_gaps,
            "reports": reports,
        }

    def audit_and_save(self, bundle, output_dir: Path) -> AuditorReport:
        """审计并把 report 保存为 json 和 md 两份文件。"""
        report = self.audit(bundle)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # JSON
        json_path = output_dir / "auditor_report.json"
        json_path.write_text(
            json.dumps(report.model_dump(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        # Markdown
        md_path = output_dir / "auditor_report.md"
        md_path.write_text(self._render_markdown(report), encoding="utf-8")

        return report

    # ============================================================
    # Hard Validation
    # ============================================================

    def _validate_profile(self, bundle, benchmark_profile, profile_id) -> List[ValidationError]:
        errors: List[ValidationError] = []
        if bundle.metadata.build_mode == "benchmark_build":
            if not profile_id:
                errors.append(ValidationError(
                    rule="benchmark_profile_id_missing",
                    message="build_mode='benchmark_build' 但 metadata.benchmark_profile_id 为空",
                ))
            elif benchmark_profile is None:
                errors.append(ValidationError(
                    rule="benchmark_profile_not_found",
                    message=f"profile_id='{profile_id}' 在 ProfileRegistry 中找不到",
                    context={"profile_id": profile_id},
                ))
        return errors

    def _validate_specs(self, specs: list, bundle) -> List[ValidationError]:
        errors: List[ValidationError] = []
        # 每条冻结 test chain 都必须有对应的 CompiledAnswerSpec
        test_chains = getattr(bundle, "test_chains", []) or []
        spec_test_ids = {s.test_id for s in specs}
        spec_id_counts = Counter(s.answer_spec_id for s in specs)
        spec_id_set = set(spec_id_counts.keys())

        for spec_id, count in spec_id_counts.items():
            if count > 1:
                errors.append(ValidationError(
                    rule="duplicate_answer_spec_id",
                    message=f"answer_spec_id='{spec_id}' 重复出现 {count} 次",
                    context={"answer_spec_id": spec_id, "count": count},
                ))

        for chain in test_chains:
            tc_id = getattr(chain, "test_id", None) or (chain.get("test_id") if isinstance(chain, dict) else None)
            if tc_id and tc_id not in spec_test_ids:
                errors.append(ValidationError(
                    rule="missing_compiled_spec",
                    message=f"TestChain '{tc_id}' 没有对应的 CompiledAnswerSpec",
                    context={"test_id": tc_id},
                ))
            nodes = getattr(chain, "nodes", None) or (chain.get("nodes") if isinstance(chain, dict) else None) or []
            for node in nodes:
                node_stage = getattr(node, "stage", None) if not isinstance(node, dict) else node.get("stage")
                node_topic_id = getattr(node, "topic_id", None) if not isinstance(node, dict) else node.get("topic_id")
                node_session_id = getattr(node, "session_id", None) if not isinstance(node, dict) else node.get("session_id")
                node_spec_id = getattr(node, "answer_spec_id", None) if not isinstance(node, dict) else node.get("answer_spec_id")

                if node_stage in {"recall", "implicit_recall", "update", "verify"} and not node_spec_id:
                    errors.append(ValidationError(
                        rule="node_missing_answer_spec_id",
                        message=(
                            f"TestChain '{tc_id}' 的节点缺少 answer_spec_id "
                            f"(session={node_session_id}, topic='{node_topic_id}', stage='{node_stage}')"
                        ),
                        context={
                            "test_id": tc_id,
                            "session_id": node_session_id,
                            "topic_id": node_topic_id,
                            "stage": node_stage,
                        },
                    ))
                elif node_spec_id and node_spec_id not in spec_id_set:
                    errors.append(ValidationError(
                        rule="node_answer_spec_not_found",
                        message=(
                            f"TestChain '{tc_id}' 的节点引用了不存在的 answer_spec_id='{node_spec_id}' "
                            f"(session={node_session_id}, topic='{node_topic_id}', stage='{node_stage}')"
                        ),
                        context={
                            "test_id": tc_id,
                            "session_id": node_session_id,
                            "topic_id": node_topic_id,
                            "stage": node_stage,
                            "answer_spec_id": node_spec_id,
                        },
                    ))
        # update 一定有 base_spec，verify 一定有 update_spec
        for spec in specs:
            if isinstance(spec, PreferenceAnswerSpec):
                if not spec.canonical_value:
                    errors.append(ValidationError(
                        rule="preference_empty_canonical_value",
                        message=f"PreferenceAnswerSpec '{spec.answer_spec_id}' 缺少 canonical_value",
                        context={"spec_id": spec.answer_spec_id, "topic_id": spec.topic_id},
                    ))
            elif isinstance(spec, ProceduralAnswerSpec):
                if not spec.canonical_steps:
                    errors.append(ValidationError(
                        rule="procedural_empty_canonical_steps",
                        message=f"ProceduralAnswerSpec '{spec.answer_spec_id}' 缺少 canonical_steps",
                        context={"spec_id": spec.answer_spec_id, "topic_id": spec.topic_id},
                    ))
            elif isinstance(spec, MemoryUpdateAnswerSpec):
                if (
                    spec.update_category == "preference"
                    and not spec.new_canonical_value
                ):
                    errors.append(ValidationError(
                        rule="memory_update_empty_preference_value",
                        message=f"MemoryUpdateAnswerSpec '{spec.answer_spec_id}' 缺少 new_canonical_value",
                        context={"spec_id": spec.answer_spec_id, "topic_id": spec.topic_id},
                    ))
                if (
                    spec.update_category == "procedural"
                    and not spec.new_canonical_steps
                ):
                    errors.append(ValidationError(
                        rule="memory_update_empty_procedural_steps",
                        message=f"MemoryUpdateAnswerSpec '{spec.answer_spec_id}' 缺少 new_canonical_steps",
                        context={"spec_id": spec.answer_spec_id, "topic_id": spec.topic_id},
                    ))
                if spec.base_spec_id and spec.base_spec_id not in spec_id_set:
                    errors.append(ValidationError(
                        rule="update_missing_base_spec",
                        message=f"MemoryUpdateAnswerSpec '{spec.answer_spec_id}' 的 base_spec_id='{spec.base_spec_id}' 不存在",
                        context={"spec_id": spec.answer_spec_id, "base_spec_id": spec.base_spec_id},
                    ))
            elif isinstance(spec, MemoryVerifyAnswerSpec):
                if spec.update_spec_id and spec.update_spec_id not in spec_id_set:
                    errors.append(ValidationError(
                        rule="verify_missing_update_spec",
                        message=f"MemoryVerifyAnswerSpec '{spec.answer_spec_id}' 的 update_spec_id='{spec.update_spec_id}' 不存在",
                        context={"spec_id": spec.answer_spec_id, "update_spec_id": spec.update_spec_id},
                    ))
            elif isinstance(spec, ReasoningAnswerSpec):
                missing_evidence_spec_ids = [
                    evidence_spec_id
                    for evidence_spec_id in spec.evidence_spec_ids
                    if evidence_spec_id not in spec_id_set
                ]
                if missing_evidence_spec_ids:
                    errors.append(ValidationError(
                        rule="reasoning_missing_evidence_spec",
                        message=(
                            f"ReasoningAnswerSpec '{spec.answer_spec_id}' 引用了不存在的 evidence_spec_ids: "
                            f"{', '.join(missing_evidence_spec_ids)}"
                        ),
                        context={
                            "spec_id": spec.answer_spec_id,
                            "missing_evidence_spec_ids": missing_evidence_spec_ids,
                        },
                    ))
        return errors

    @staticmethod
    def _node_stage_from_ref(test_id: Optional[str], lifecycle_stage: Optional[str]) -> Optional[str]:
        if lifecycle_stage == "recall" and test_id:
            if test_id.endswith(":post_update_recall") or test_id.endswith(":post_update2_recall"):
                return "verify"
        return lifecycle_stage

    @staticmethod
    def _script_entry_parts(entry: Any) -> tuple[Optional[int], Dict[str, Any]]:
        if isinstance(entry, dict):
            return entry.get("session_id"), dict(entry.get("script_json") or {})
        return getattr(entry, "session_id", None), dict(getattr(entry, "script_json", None) or {})

    def _validate_stage_test_refs(self, bundle) -> List[ValidationError]:
        """校验 TestNode 能在对应 session 的 Stage.test_refs 中唯一落点。"""
        scripts = getattr(bundle, "scripts", []) or []
        test_chains = getattr(bundle, "test_chains", []) or []
        if not scripts or not test_chains:
            return []

        refs_by_session: Dict[int, List[Dict[str, Any]]] = {}
        for entry in scripts:
            session_id, script_json = self._script_entry_parts(entry)
            if session_id is None:
                continue
            refs: List[Dict[str, Any]] = []
            for stage_index, stage in enumerate(script_json.get("stages") or []):
                for ref in stage.get("test_refs") or []:
                    item = dict(ref)
                    item["_stage_index"] = stage_index
                    refs.append(item)
            refs_by_session[session_id] = refs

        errors: List[ValidationError] = []
        for chain in test_chains:
            tc_id = getattr(chain, "test_id", None) or (chain.get("test_id") if isinstance(chain, dict) else None)
            nodes = getattr(chain, "nodes", None) or (chain.get("nodes") if isinstance(chain, dict) else None) or []
            for node in nodes:
                node_stage = getattr(node, "stage", None) if not isinstance(node, dict) else node.get("stage")
                node_topic_id = getattr(node, "topic_id", None) if not isinstance(node, dict) else node.get("topic_id")
                node_session_id = getattr(node, "session_id", None) if not isinstance(node, dict) else node.get("session_id")
                node_spec_id = getattr(node, "answer_spec_id", None) if not isinstance(node, dict) else node.get("answer_spec_id")
                if node_session_id is None or not node_stage:
                    continue

                candidates: List[Dict[str, Any]] = []
                for ref in refs_by_session.get(node_session_id, []):
                    ref_test_id = ref.get("test_id")
                    if ref_test_id != tc_id:
                        continue
                    if node_topic_id and ref.get("topic_id") and ref.get("topic_id") != node_topic_id:
                        continue
                    ref_stage = self._node_stage_from_ref(ref_test_id, ref.get("lifecycle_stage"))
                    if ref_stage != node_stage:
                        continue
                    if node_spec_id and ref.get("answer_spec_id") and ref.get("answer_spec_id") != node_spec_id:
                        continue
                    candidates.append(ref)

                context = {
                    "test_id": tc_id,
                    "session_id": node_session_id,
                    "topic_id": node_topic_id,
                    "stage": node_stage,
                    "answer_spec_id": node_spec_id,
                }
                if not candidates:
                    errors.append(ValidationError(
                        rule="missing_stage_test_ref",
                        message=(
                            f"TestChain '{tc_id}' 的节点在 session={node_session_id} "
                            f"没有对应 Stage.test_refs（topic='{node_topic_id}', stage='{node_stage}'）"
                        ),
                        context=context,
                    ))
                elif len(candidates) > 1:
                    errors.append(ValidationError(
                        rule="duplicate_stage_test_ref",
                        message=(
                            f"TestChain '{tc_id}' 的节点在 session={node_session_id} "
                            f"匹配到多个 Stage.test_refs（topic='{node_topic_id}', stage='{node_stage}'）"
                        ),
                        context={**context, "stage_indices": [c.get("_stage_index") for c in candidates]},
                    ))

        return errors

    def _validate_topic_requires(self, specs: list, benchmark_profile) -> List[ValidationError]:
        """校验 topic.requires 与 profile tags 的一致性。"""
        errors: List[ValidationError] = []
        if benchmark_profile is None:
            return errors

        try:
            from miletalk.data_catalog.registry import PREFERENCE_TOPICS
        except ImportError:
            return errors

        car_type = benchmark_profile.get_car_type()
        tags = set(benchmark_profile.tags)

        for spec in specs:
            topic_id = getattr(spec, "topic_id", None)
            if not topic_id:
                continue
            topic = next((t for t in PREFERENCE_TOPICS if t.id == topic_id), None)
            if topic is None:
                continue
            requires = getattr(topic, "requires", None)
            if not requires:
                continue
            # 校验 car_type 约束
            req_car = requires.get("car_type")
            if req_car:
                if req_car == "electric" and car_type != "electric":
                    errors.append(ValidationError(
                        rule="topic_requires_mismatch",
                        message=(
                            f"Topic '{topic_id}' requires car_type=electric，"
                            f"但 profile '{benchmark_profile.id}' 的 car_type='{car_type}'"
                        ),
                        context={"topic_id": topic_id, "profile_id": benchmark_profile.id, "required": req_car, "actual": car_type},
                    ))
                elif req_car == "fuel" and car_type not in ("fuel", "phev"):
                    errors.append(ValidationError(
                        rule="topic_requires_mismatch",
                        message=(
                            f"Topic '{topic_id}' requires car_type=fuel，"
                            f"但 profile '{benchmark_profile.id}' 的 car_type='{car_type}'"
                        ),
                        context={"topic_id": topic_id, "profile_id": benchmark_profile.id, "required": req_car, "actual": car_type},
                    ))
        return errors

    def _validate_update_verify_chain(self, specs: list) -> List[ValidationError]:
        """verify 一定紧跟 update，且 verify_mode 合法。"""
        errors: List[ValidationError] = []
        for spec in specs:
            if isinstance(spec, MemoryVerifyAnswerSpec):
                if not spec.verify_mode:
                    errors.append(ValidationError(
                        rule="verify_missing_mode",
                        message=f"MemoryVerifyAnswerSpec '{spec.answer_spec_id}' 缺少 verify_mode",
                        context={"spec_id": spec.answer_spec_id},
                    ))
        return errors

    def _validate_avoidance_false_memories(self, specs: list, bundle) -> List[ValidationError]:
        """avoidance false memory 不能与同 workload 的冻结真值冲突。"""
        candidates = [
            false_memory_from_payload({
                "false_memory_id": spec.false_memory_id or spec.answer_spec_id,
                "false_memory_description": spec.false_memory_description,
                "false_memory_category": spec.false_memory_category,
                "expected_behavior": spec.expected_behavior,
            })
            for spec in specs
            if isinstance(spec, AvoidanceAnswerSpec)
        ]
        if not candidates:
            return []

        truth_texts = collect_workload_truth_texts(specs, bundle)
        conflicts = find_false_memory_conflicts(candidates, truth_texts)
        return [
            ValidationError(
                rule="avoidance_false_memory_conflict",
                message=(
                    f"Avoidance false memory '{conflict.false_memory_id}' "
                    f"与真实事实 '{conflict.truth_source}' 冲突"
                ),
                context=conflict.model_dump(),
            )
            for conflict in conflicts
        ]

    # ============================================================
    # Coverage Report
    # ============================================================

    def _build_coverage(self, bundle, specs: list) -> CoverageReport:
        report = CoverageReport()
        scripts = getattr(bundle, "scripts", []) or []
        report.total_scripts = len(scripts)
        report.total_cases = len(specs)

        cap_counts: Dict[str, int] = {}
        lc_counts: Dict[str, int] = {}
        ct_counts: Dict[str, int] = {}
        topics_covered = set()

        for spec in specs:
            # capability 分类
            cap = self._spec_to_capability(spec)
            cap_counts[cap] = cap_counts.get(cap, 0) + 1

            # lifecycle 分类
            lc = self._spec_to_lifecycle(spec)
            if lc:
                lc_counts[lc] = lc_counts.get(lc, 0) + 1

            # case_type 分类
            ct = self._spec_to_case_type(spec)
            if ct:
                ct_counts[ct] = ct_counts.get(ct, 0) + 1

            # 覆盖 topic
            topic_id = getattr(spec, "topic_id", None) or getattr(spec, "memory_topic_id", None)
            if topic_id:
                topics_covered.add(topic_id)
            if isinstance(spec, ReasoningAnswerSpec):
                topics_covered.update(spec.evidence_ids)

        report.capability_counts = cap_counts
        report.lifecycle_counts = lc_counts
        report.case_type_counts = ct_counts
        report.topics_covered = sorted(topics_covered)

        # 统计定义了但未被覆盖的 topic
        report.topics_defined_not_covered = self._get_uncovered_topics(topics_covered)

        return report

    def _check_coverage_targets(self, coverage: CoverageReport) -> Dict[str, Any]:
        gaps: Dict[str, Any] = {}

        for cap, required in self._targets.capability_targets.items():
            actual = coverage.capability_counts.get(cap, 0)
            if required > 0 and actual < required:
                gaps[f"capability:{cap}"] = {"required": required, "actual": actual}

        for lc, required in self._targets.lifecycle_targets.items():
            actual = coverage.lifecycle_counts.get(lc, 0)
            if required > 0 and actual < required:
                gaps[f"lifecycle:{lc}"] = {"required": required, "actual": actual}

        for ct, required in self._targets.case_type_targets.items():
            actual = coverage.case_type_counts.get(ct, 0)
            if required > 0 and actual < required:
                gaps[f"case_type:{ct}"] = {"required": required, "actual": actual}

        return gaps

    # ============================================================
    # 辅助映射
    # ============================================================

    @staticmethod
    def _spec_to_capability(spec) -> str:
        if isinstance(spec, ScheduleAnswerSpec):
            return "memory"
        if isinstance(spec, PreferenceAnswerSpec):
            return "preference"
        if isinstance(spec, ProceduralAnswerSpec):
            return "procedural"
        if isinstance(spec, AvoidanceAnswerSpec):
            return "avoidance"
        if isinstance(spec, NavigationAnswerSpec):
            return "navigation"
        if isinstance(spec, ReasoningAnswerSpec):
            return "reasoning"
        if isinstance(spec, MemoryUpdateAnswerSpec):
            return spec.update_category  # 'preference' or 'procedural'
        if isinstance(spec, MemoryVerifyAnswerSpec):
            return spec.update_category
        return "unknown"

    @staticmethod
    def _spec_to_lifecycle(spec) -> Optional[str]:
        if isinstance(spec, (PreferenceAnswerSpec, ProceduralAnswerSpec)):
            return spec.lifecycle_stage
        if isinstance(spec, ScheduleAnswerSpec):
            return "setup"
        if isinstance(spec, MemoryUpdateAnswerSpec):
            return "update"
        if isinstance(spec, MemoryVerifyAnswerSpec):
            return "verify"
        return None

    @staticmethod
    def _spec_to_case_type(spec) -> Optional[str]:
        if isinstance(spec, ScheduleAnswerSpec):
            return "schedule"
        if isinstance(spec, PreferenceAnswerSpec) and spec.lifecycle_stage == "recall":
            return "preference_recall"
        if isinstance(spec, ProceduralAnswerSpec) and spec.lifecycle_stage == "recall":
            return "procedural_recall_explicit"
        if isinstance(spec, AvoidanceAnswerSpec):
            return "avoidance"
        if isinstance(spec, ReasoningAnswerSpec):
            return "preference_reasoning"
        if isinstance(spec, MemoryUpdateAnswerSpec):
            return "memory_update"
        if isinstance(spec, MemoryVerifyAnswerSpec):
            return "memory_update_verify"
        return None

    @staticmethod
    def _get_uncovered_topics(covered: set) -> List[str]:
        """返回在 catalog 中定义但 benchmark 未覆盖的 topic_id 列表。"""
        try:
            from miletalk.data_catalog.registry import PREFERENCE_TOPICS, PROCEDURAL_TOPICS
            all_ids = {t.id for t in PREFERENCE_TOPICS} | {t.id for t in PROCEDURAL_TOPICS}
            return sorted(all_ids - covered)
        except ImportError:
            return []

    # ============================================================
    # Markdown 渲染
    # ============================================================

    @staticmethod
    def _render_markdown(report: AuditorReport) -> str:
        lines = [
            "# BenchmarkAuditor Report",
            "",
            f"**Profile ID**: {report.profile_id or 'N/A'}",
            f"**Passed**: {'✅ Yes' if report.passed else '❌ No'}",
            "",
        ]

        if report.validation_errors:
            lines.append("## ❌ Validation Errors")
            lines.append("")
            for e in report.validation_errors:
                lines.append(f"- **[{e.rule}]** {e.message}")
                if e.context:
                    lines.append(f"  - context: `{e.context}`")
            lines.append("")

        cov = report.coverage
        lines += [
            "## 📊 Coverage Report",
            "",
            f"- Total scripts: {cov.total_scripts}",
            f"- Total compiled specs: {cov.total_cases}",
            "",
            "### Capability Distribution",
            "",
        ]
        for k, v in sorted(cov.capability_counts.items()):
            lines.append(f"- {k}: {v}")

        lines += ["", "### Lifecycle Distribution", ""]
        for k, v in sorted(cov.lifecycle_counts.items()):
            lines.append(f"- {k}: {v}")

        lines += ["", "### Case Type Distribution", ""]
        for k, v in sorted(cov.case_type_counts.items()):
            lines.append(f"- {k}: {v}")

        lines += ["", "### Topics Covered", ""]
        for t in cov.topics_covered:
            lines.append(f"- {t}")

        if cov.topics_defined_not_covered:
            lines += ["", "### Topics Defined but Not Covered", ""]
            for t in cov.topics_defined_not_covered:
                lines.append(f"- {t}")

        if cov.target_gaps:
            lines += ["", "### ⚠️ Coverage Gaps (targets not met)", ""]
            for key, gap in sorted(cov.target_gaps.items()):
                lines.append(f"- **{key}**: required={gap['required']}, actual={gap['actual']}")

        return "\n".join(lines) + "\n"
