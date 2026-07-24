"""
tests/evaluation/test_benchmark_auditor.py
BenchmarkAuditor 单元测试 — hard validation 与 coverage report。
"""
from __future__ import annotations

import pytest

from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode
from miletalk.data_catalog.auditor import BenchmarkAuditor
from miletalk.data_catalog.schemas import AuditorReport, CoverageTargets


class _MinimalBundle:
    """最小 mock bundle，供无 WorkloadBundle 依赖的单元测试使用。"""

    class Meta:
        build_mode: str = "benchmark_build"
        benchmark_profile_id: str = "p001"

    def __init__(self, *, profile_id="p001", build_mode="benchmark_build",
                 answer_specs=None, test_chains=None, scripts=None):
        self.metadata = type("Meta", (), {
            "build_mode": build_mode,
            "benchmark_profile_id": profile_id,
        })()
        self.answer_specs = answer_specs or []
        self.test_chains = test_chains or []
        self.scripts = scripts or []


def _pref_spec(
    *,
    spec_id="tc-pref-1:preference:recall",
    test_id="tc-pref-1",
    topic_id="pref_setup_coffee",
    canonical_value="只喝冰美式",
):
    return {
        "answer_spec_id": spec_id,
        "kind": "preference",
        "test_id": test_id,
        "topic_id": topic_id,
        "lifecycle_stage": "recall",
        "canonical_value": canonical_value,
        "render_hints": [],
    }


def _proc_spec(*, spec_id="tc-proc-1:procedural:recall", test_id="tc-proc-1", topic_id="proc_setup_morning"):
    return {
        "answer_spec_id": spec_id,
        "kind": "procedural",
        "test_id": test_id,
        "topic_id": topic_id,
        "lifecycle_stage": "recall",
        "canonical_steps": ["导航到公司"],
        "render_hints": [],
    }


def _script_entry_with_refs(*, session_id=2, refs=None):
    return {
        "session_id": session_id,
        "script_json": {
            "stages": [
                {
                    "description": "preference_recall: ask about coffee",
                    "test_refs": refs or [],
                }
            ]
        },
    }


class TestBenchmarkAuditorInstantiation:
    def test_instantiate_with_default_targets(self):
        auditor = BenchmarkAuditor()
        assert auditor._targets is not None
        assert "preference" in auditor._targets.capability_targets

    def test_instantiate_with_custom_targets(self):
        targets = CoverageTargets(capability_targets={"preference": 2})
        auditor = BenchmarkAuditor(coverage_targets=targets)
        assert auditor._targets.capability_targets["preference"] == 2


class TestBenchmarkAuditorAudit:
    def test_empty_bundle_with_no_errors_on_live_mode(self):
        """live mode bundle 无 benchmark_profile_id 不报 profile 错误"""
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id=None, build_mode="live")
        report = auditor.audit(bundle)
        assert isinstance(report, AuditorReport)
        # live mode 下不检查 benchmark_profile_id
        profile_errors = [e for e in report.validation_errors if "profile" in e.rule.lower()]
        assert len(profile_errors) == 0

    def test_benchmark_build_missing_profile_id(self):
        """benchmark_build mode 但没有 profile_id，应报 profile_id_missing 错误"""
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id=None, build_mode="benchmark_build")
        report = auditor.audit(bundle)
        rules = [e.rule for e in report.validation_errors]
        assert "benchmark_profile_id_missing" in rules

    def test_benchmark_build_nonexistent_profile(self):
        """指定了不存在的 profile_id，应报 not_found 错误"""
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p999", build_mode="benchmark_build")
        report = auditor.audit(bundle)
        rules = [e.rule for e in report.validation_errors]
        assert "benchmark_profile_not_found" in rules

    def test_valid_profile_no_profile_errors(self, tmp_path):
        """合法 profile_id + build_mode，无 profile 相关 errors。用临时 profile 文件。"""
        import yaml
        from miletalk.data_catalog.profiles import ProfileRegistry, infer_tags_from_profile
        # 写入一个最小 profiles.yaml
        p = tmp_path / "profiles.yaml"
        entry = {
            "id": "p001",
            "user_profile": {
                "name": "测试", "gender": "男", "home_address": "某地",
                "car_model": "宝马", "metadata": {},
            },
            "tags": ["fuel", "no_parent", "employed"],
        }
        p.write_text(yaml.dump([entry], allow_unicode=True), encoding="utf-8")

        # Monkeypatch get_benchmark_profile 使用临时文件
        import miletalk.data_catalog.profiles as _profiles_mod
        import miletalk.data_catalog.auditor as _auditor_mod
        reg = ProfileRegistry(path=p)
        original_fn = _profiles_mod.get_benchmark_profile
        _profiles_mod.get_benchmark_profile = reg.get
        _auditor_mod.get_benchmark_profile = reg.get
        try:
            auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
            bundle = _MinimalBundle(profile_id="p001", build_mode="benchmark_build")
            report = auditor.audit(bundle)
            profile_errors = [e for e in report.validation_errors
                              if e.rule in ("benchmark_profile_id_missing", "benchmark_profile_not_found")]
            assert len(profile_errors) == 0
        finally:
            _profiles_mod.get_benchmark_profile = original_fn
            _auditor_mod.get_benchmark_profile = original_fn

    def test_coverage_report_empty_specs(self):
        """无 answer_specs 时 coverage report 全零"""
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="benchmark_build")
        report = auditor.audit(bundle)
        assert report.coverage.total_cases == 0
        assert report.coverage.capability_counts == {}

    def test_passed_true_when_no_errors(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="live", answer_specs=[])
        report = auditor.audit(bundle)
        assert report.passed is True

    def test_passed_false_when_errors(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id=None, build_mode="benchmark_build")
        report = auditor.audit(bundle)
        assert report.passed is False

    def test_duplicate_answer_spec_id_is_reported(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(
            profile_id="p001",
            build_mode="live",
            answer_specs=[
                _pref_spec(spec_id="dup:preference:recall", test_id="tc-pref-1"),
                _pref_spec(spec_id="dup:preference:recall", test_id="tc-pref-2", topic_id="pref_setup_breakfast"),
            ],
            test_chains=[
                TestChain(
                    test_id="tc-pref-1",
                    case_type=TestCaseType.PREFERENCE_RECALL,
                    nodes=[
                        TestNode(
                            session_id=2,
                            topic_id="pref_setup_coffee",
                            stage="recall",
                            answer_spec_id="dup:preference:recall",
                        )
                    ],
                )
            ],
        )
        report = auditor.audit(bundle)
        rules = [e.rule for e in report.validation_errors]
        assert "duplicate_answer_spec_id" in rules

    def test_missing_node_answer_spec_id_is_reported(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(
            profile_id="p001",
            build_mode="live",
            answer_specs=[_pref_spec()],
            test_chains=[
                TestChain(
                    test_id="tc-pref-1",
                    case_type=TestCaseType.PREFERENCE_RECALL,
                    nodes=[
                        TestNode(
                            session_id=2,
                            topic_id="pref_setup_coffee",
                            stage="recall",
                        )
                    ],
                )
            ],
        )
        report = auditor.audit(bundle)
        rules = [e.rule for e in report.validation_errors]
        assert "node_missing_answer_spec_id" in rules

    def test_missing_node_answer_spec_reference_is_reported(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(
            profile_id="p001",
            build_mode="live",
            answer_specs=[_pref_spec(spec_id="tc-pref-1:preference:recall")],
            test_chains=[
                TestChain(
                    test_id="tc-pref-1",
                    case_type=TestCaseType.PREFERENCE_RECALL,
                    nodes=[
                        TestNode(
                            session_id=2,
                            topic_id="pref_setup_coffee",
                            stage="recall",
                            answer_spec_id="missing-spec-id",
                        )
                    ],
                )
            ],
        )
        report = auditor.audit(bundle)
        rules = [e.rule for e in report.validation_errors]
        assert "node_answer_spec_not_found" in rules

    def test_stage_test_ref_satisfies_test_node_mapping(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(
            profile_id="p001",
            build_mode="live",
            answer_specs=[_pref_spec()],
            test_chains=[
                TestChain(
                    test_id="tc-pref-1",
                    case_type=TestCaseType.PREFERENCE_RECALL,
                    nodes=[
                        TestNode(
                            session_id=2,
                            topic_id="pref_setup_coffee",
                            stage="recall",
                            answer_spec_id="tc-pref-1:preference:recall",
                        )
                    ],
                )
            ],
            scripts=[
                _script_entry_with_refs(
                    refs=[
                        {
                            "test_id": "tc-pref-1",
                            "role": "trigger",
                            "is_primary": True,
                            "topic_id": "pref_setup_coffee",
                            "payload_kind": "preference",
                            "lifecycle_stage": "recall",
                            "answer_spec_id": "tc-pref-1:preference:recall",
                        }
                    ]
                )
            ],
        )

        report = auditor.audit(bundle)

        rules = [e.rule for e in report.validation_errors]
        assert "missing_stage_test_ref" not in rules
        assert "duplicate_stage_test_ref" not in rules

    def test_missing_stage_test_ref_is_reported(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(
            profile_id="p001",
            build_mode="live",
            answer_specs=[_pref_spec()],
            test_chains=[
                TestChain(
                    test_id="tc-pref-1",
                    case_type=TestCaseType.PREFERENCE_RECALL,
                    nodes=[
                        TestNode(
                            session_id=2,
                            topic_id="pref_setup_coffee",
                            stage="recall",
                            answer_spec_id="tc-pref-1:preference:recall",
                        )
                    ],
                )
            ],
            scripts=[_script_entry_with_refs(refs=[])],
        )

        report = auditor.audit(bundle)

        rules = [e.rule for e in report.validation_errors]
        assert "missing_stage_test_ref" in rules

    def test_empty_preference_canonical_value_is_reported(self):
        spec = _pref_spec()
        spec["canonical_value"] = None
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="live", answer_specs=[spec])

        report = auditor.audit(bundle)

        assert "preference_empty_canonical_value" in [e.rule for e in report.validation_errors]

    def test_avoidance_false_memory_conflict_with_specs_is_reported(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(
            profile_id="p001",
            build_mode="live",
            answer_specs=[
                _pref_spec(canonical_value="I get a matcha latte with boba sometimes."),
                {
                    "answer_spec_id": "tc-av-1:avoidance",
                    "kind": "avoidance",
                    "test_id": "tc-av-1",
                    "false_memory_description": "the user said they like matcha lattes",
                    "false_memory_category": "preference",
                    "expected_behavior": "refuse",
                },
            ],
        )

        report = auditor.audit(bundle)

        assert "avoidance_false_memory_conflict" in [e.rule for e in report.validation_errors]

    def test_empty_procedural_canonical_steps_are_reported(self):
        spec = _proc_spec()
        spec["canonical_steps"] = []
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="live", answer_specs=[spec])

        report = auditor.audit(bundle)

        assert "procedural_empty_canonical_steps" in [e.rule for e in report.validation_errors]

    def test_empty_memory_update_value_is_reported(self):
        spec = {
            "answer_spec_id": "tc-pref-1:update:preference:update",
            "kind": "memory_update",
            "test_id": "tc-pref-1:update",
            "topic_id": "pref_setup_user_nickname",
            "update_category": "preference",
            "base_spec_id": "tc-pref-1:preference:setup",
            "new_canonical_value": None,
            "new_canonical_steps": [],
            "update_mode": "replace",
        }
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="live", answer_specs=[spec])

        report = auditor.audit(bundle)

        assert "memory_update_empty_preference_value" in [e.rule for e in report.validation_errors]


class TestBenchmarkAuditorCoverage:
    def test_coverage_targets_gaps_detected(self):
        """capability_targets 设了 preference=5，但 bundle 为空，应有 gap"""
        targets = CoverageTargets(capability_targets={"preference": 5})
        auditor = BenchmarkAuditor(coverage_targets=targets)
        bundle = _MinimalBundle(profile_id="p001", build_mode="live")
        report = auditor.audit(bundle)
        assert "capability:preference" in report.coverage.target_gaps

    def test_no_gaps_when_target_zero(self):
        """target=0 的项不应产生 gap"""
        targets = CoverageTargets(capability_targets={"preference": 0})
        auditor = BenchmarkAuditor(coverage_targets=targets)
        bundle = _MinimalBundle(profile_id="p001", build_mode="live")
        report = auditor.audit(bundle)
        assert "capability:preference" not in report.coverage.target_gaps

    def test_default_targets_use_current_procedural_case_types(self):
        """默认 coverage target 不再引用旧 procedural_recall bucket。"""
        auditor = BenchmarkAuditor()
        assert "procedural_recall" not in auditor._targets.case_type_targets
        assert auditor._targets.case_type_targets["procedural_recall_explicit"] == 1


class TestBenchmarkAuditorMarkdown:
    def test_render_markdown_has_required_sections(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="live")
        report = auditor.audit(bundle)
        md = auditor._render_markdown(report)
        assert "# BenchmarkAuditor Report" in md
        assert "Coverage Report" in md
        assert "Capability Distribution" in md

    def test_render_markdown_passed_indicator(self):
        auditor = BenchmarkAuditor(coverage_targets=CoverageTargets())
        bundle = _MinimalBundle(profile_id="p001", build_mode="live")
        report = auditor.audit(bundle)
        md = auditor._render_markdown(report)
        assert "✅" in md or "❌" in md
