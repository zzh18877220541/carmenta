"""
CLI 契约测试 — 验证 run_eval.py 的子命令解析和参数互斥。

不会真正启动 pipeline，只测 argparse 层。
"""
import argparse
import importlib
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RUN_EVAL = str(PROJECT_ROOT / "scripts" / "run_eval.py")


def _load_run_eval_module():
    spec = importlib.util.spec_from_file_location("run_eval_module", RUN_EVAL)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _run(args: list[str], expect_ok: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(
        [sys.executable, RUN_EVAL] + args,
        capture_output=True, text=True, timeout=10,
    )
    if expect_ok:
        assert result.returncode == 0, f"stdout={result.stdout}\nstderr={result.stderr}"
    return result


class TestHelpOutput:
    def test_top_level_help(self):
        r = _run(["--help"])
        assert "build-workload" in r.stdout
        assert "eval" in r.stdout  # inspect-workload removed; merged into build-workload
        assert "eval" in r.stdout
        assert "batch-eval" in r.stdout
        assert "compare" in r.stdout
        assert "benchmark-generate-profiles" in r.stdout
        assert "benchmark-build" in r.stdout
        assert "benchmark-replay" in r.stdout
        assert "benchmark-audit" in r.stdout

    def test_build_workload_help(self):
        r = _run(["build-workload", "--help"])
        assert "--profile" in r.stdout

    def test_eval_help(self):
        r = _run(["eval", "--help"])
        assert "--workload" in r.stdout
        assert "--assistant-type" in r.stdout

    def test_batch_eval_help(self):
        r = _run(["batch-eval", "--help"])
        assert "--workload" in r.stdout
        assert "--assistants" in r.stdout

    def test_benchmark_generate_profiles_help(self):
        r = _run(["benchmark-generate-profiles", "--help"])
        assert "--count" in r.stdout
        assert "--append" in r.stdout

    def test_benchmark_build_help_includes_schedule_layout(self):
        r = _run(["benchmark-build", "--help"])
        assert "--schedule-layout" in r.stdout
        assert "weekday-template" in r.stdout


class TestRequiredArgs:
    def test_eval_requires_workload(self):
        r = _run(["eval"], expect_ok=False)
        assert r.returncode != 0
        assert "workload" in r.stderr.lower() or "required" in r.stderr.lower()

    def test_no_subcommand_fails(self):
        r = _run([], expect_ok=False)
        assert r.returncode != 0


class TestNoLegacyFlags:
    def test_no_benchmark_flag(self):
        r = _run(["eval", "--benchmark", "/tmp/fake.json"], expect_ok=False)
        assert r.returncode != 0


class TestBenchmarkGenerateProfilesCommand:
    def test_append_uses_next_available_profile_id(self, tmp_path, monkeypatch):
        run_eval = _load_run_eval_module()

        output_path = tmp_path / "profiles.yaml"
        output_path.write_text(
            "# header\n\n- id: p001\n  user_profile:\n    name: Existing User\n    gender: Male\n    home_address: 14 Garrowby Boulevard, Bramleigh\n    metadata: {}\n  tags: [fuel]\n",
            encoding="utf-8",
        )

        from miletalk.core.models import UserProfile
        profile_generator_mod = importlib.import_module("miletalk.evaluation.agents.profile_generator")

        dummy_profile = UserProfile(
            name="New User",
            gender="female",
            home_address="7 Ellesmere Way, Costermere",
            work_address="Northgate Business Park",
            car_model="Veltrix Model E",
            metadata={"occupation": "Engineer"},
        )

        monkeypatch.setattr(
            profile_generator_mod.profile_generator,
            "generate_profile",
            lambda *args, **kwargs: dummy_profile,
        )

        args = argparse.Namespace(count=1, output=str(output_path), append=True)
        run_eval.cmd_benchmark_generate_profiles(args)

        content = output_path.read_text(encoding="utf-8")
        assert "- id: p001" in content
        assert "- id: p002" in content
        assert content.count("- id: p001") == 1

    def test_diversity_hint_is_passed_to_generate_profile(self, tmp_path, monkeypatch):
        """Every call to generate_profile should pass a non-empty diversity_hint."""
        run_eval = _load_run_eval_module()

        output_path = tmp_path / "profiles.yaml"
        from miletalk.core.models import UserProfile
        profile_generator_mod = importlib.import_module("miletalk.evaluation.agents.profile_generator")

        dummy_profile = UserProfile(
            name="Alex Carter",
            gender="male",
            home_address="14 Garrowby Boulevard, Calbridge District, Bramleigh",
            car_model="Vorenza Sedan 2.0",
            metadata={"occupation": "Engineer"},
        )

        hints_captured: list[str] = []

        def fake_generate(*args, diversity_hint=None, **kwargs):
            if diversity_hint:
                hints_captured.append(diversity_hint)
            return dummy_profile

        monkeypatch.setattr(
            profile_generator_mod.profile_generator,
            "generate_profile",
            fake_generate,
        )

        args = argparse.Namespace(count=3, output=str(output_path), append=False)
        run_eval.cmd_benchmark_generate_profiles(args)

        assert len(hints_captured) == 3
        genders = []
        cities = []
        for h in hints_captured:
            for gender in ["male", "female"]:
                if f"gender: {gender}" in h:
                    genders.append(gender)
            from miletalk.world.schema import CITY_REGISTRY
            for slug in CITY_REGISTRY:
                if slug in h:
                    cities.append(slug)
        assert genders, "diversity_hint should contain a gender constraint"
        assert cities, "diversity_hint should contain a city constraint"
        assert len(set(cities)) > 1, "3 profiles should have different city constraints"


class TestBuildWorkloadThreeStage:
    def test_build_path_creates_prompt_callback_factory_by_default(self, tmp_path, monkeypatch):
        run_eval = _load_run_eval_module()

        import miletalk.configs as cfg
        import miletalk.evaluation.workload_builder as workload_builder_mod
        from miletalk.presentation.output_manager import PromptLoggingCallbackFactory

        monkeypatch.setattr(run_eval, "_load_user_profile", lambda benchmark_profile_id=None: object())
        monkeypatch.setattr(run_eval, "_init_profiling", lambda output_dir: None)

        monkeypatch.setattr(cfg, "DAY_COUNT", 1, raising=False)
        monkeypatch.setattr(cfg, "MEMORY_COUNT", 0, raising=False)
        monkeypatch.setattr(cfg, "NAVIGATION_COUNT", 0, raising=False)
        monkeypatch.setattr(cfg, "GAP_RANGE", (0, 1), raising=False)
        monkeypatch.setattr(cfg, "SCHEDULE_LAYOUT", "weekday-template", raising=False)
        monkeypatch.setattr(cfg, "MEMORY_GAP_DAY_RANGE", (0, 1), raising=False)
        monkeypatch.setattr(cfg, "WORKDAY_OPTIONAL_RANGE", (0, 0), raising=False)
        monkeypatch.setattr(cfg, "WEEKEND_OPTIONAL_RANGE", (0, 0), raising=False)
        monkeypatch.setattr(cfg, "CALENDAR_ANCHOR_DATE", "2024-06-17", raising=False)
        monkeypatch.setattr(cfg, "PREFERENCE_COUNT", 0, raising=False)
        monkeypatch.setattr(cfg, "PROCEDURAL_COUNT", 0, raising=False)
        monkeypatch.setattr(cfg, "AVOIDANCE_COUNT", 0, raising=False)
        monkeypatch.setattr(cfg, "SECOND_ROUND_PREFERENCE", 0, raising=False)
        monkeypatch.setattr(cfg, "SECOND_ROUND_PROCEDURAL", 0, raising=False)
        monkeypatch.setattr(cfg, "TOPIC_COUNTS", {"general_count": 1, "tool_count": 1}, raising=False)
        monkeypatch.setattr(cfg, "ENABLE_CONSOLE", False, raising=False)

        captured = {}

        def fake_build_workload(**kwargs):
            captured.update(kwargs)
            return object()

        monkeypatch.setattr(workload_builder_mod, "build_workload", fake_build_workload)

        class DummyOutputManager:
            output_dir = tmp_path

        run_eval._build_workload_three_stage(
            output_manager=DummyOutputManager(),
            benchmark_profile_id="p008",
        )

        assert isinstance(captured["callback_factory"], PromptLoggingCallbackFactory)
        assert captured["callback_factory"].enabled is True
