"""
CLI 契约测试 — 验证 run_all.py 的子命令解析和参数互斥。

不会真正启动 pipeline，只测 argparse 层。
"""
import argparse
import importlib
import importlib.util
import json
import subprocess
import sys
from types import SimpleNamespace
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RUN_ALL = str(PROJECT_ROOT / "scripts" / "run_all.py")


def _run(args: list[str], expect_ok: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(
        [sys.executable, RUN_ALL] + args,
        capture_output=True, text=True, timeout=10,
    )
    if expect_ok:
        assert result.returncode == 0, f"stdout={result.stdout}\nstderr={result.stderr}"
    return result


class TestHelpOutput:
    def test_top_level_help(self):
        r = _run(["--help"])
        assert "benchmark" in r.stdout
        assert "benchmark-full" in r.stdout
        assert "--steps" in r.stdout
        assert "--benchmark-profile" in r.stdout
        assert "--assistant" in r.stdout

    def test_benchmark_profile_default(self):
        r = _run(["--help"])
        assert "p001" in r.stdout
        assert "smoke" in r.stdout


class TestRequiredArgs:
    def test_no_args_fails(self):
        r = _run([], expect_ok=False)
        assert r.returncode != 0

    def test_unknown_step_fails(self):
        r = _run(["--steps", "nonexistent"], expect_ok=False)
        assert r.returncode != 0


class TestIndividualScriptsHelp:
    def test_build_workload_help(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "build_workload.py"), "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode == 0
        assert "--profile" in r.stdout

    def test_eval_workload_help(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "eval_workload.py"), "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode == 0
        assert "--workload" in r.stdout
        assert "--assistant-type" in r.stdout

    def test_benchmark_replay_help(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "benchmark_replay.py"), "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode == 0
        assert "--workload" in r.stdout
        assert "--assistant-type" in r.stdout
        assert "benchmark-replay" in r.stdout

    def test_batch_eval_help(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "batch_eval.py"), "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode == 0
        assert "--workload" in r.stdout
        assert "--assistants" in r.stdout

    def test_benchmark_generate_profiles_help(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "benchmark_generate_profiles.py"), "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode == 0
        assert "--count" in r.stdout
        assert "--append" in r.stdout

    def test_benchmark_build_help_includes_schedule_layout(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "benchmark_build.py"), "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode == 0
        assert "--schedule-layout" in r.stdout
        assert "weekday-template" in r.stdout


class TestNoLegacyFlags:
    def test_no_benchmark_flag(self):
        r = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts" / "eval_workload.py"), "--benchmark", "/tmp/fake.json"],
            capture_output=True, text=True, timeout=10,
        )
        assert r.returncode != 0


class TestWorkloadReplayWrappers:
    def _load_script_module(self, filename: str, module_name: str):
        scripts_dir = str(PROJECT_ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        spec = importlib.util.spec_from_file_location(
            module_name,
            str(PROJECT_ROOT / "scripts" / filename),
        )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module

    def test_benchmark_replay_is_thin_wrapper_over_shared_eval(self, monkeypatch):
        benchmark_replay = self._load_script_module("benchmark_replay.py", "benchmark_replay_module")
        captured = {}

        class DummyParser:
            def parse_args(self, argv=None):
                captured["argv"] = argv
                return argparse.Namespace(workload="workload.json", assistant_type="carmenta")

        def fake_build_parser(**kwargs):
            captured["parser_kwargs"] = kwargs
            return DummyParser()

        def fake_run_workload_eval(args, **kwargs):
            captured["args"] = args
            captured["run_kwargs"] = kwargs

        monkeypatch.setattr(benchmark_replay, "build_workload_eval_parser", fake_build_parser)
        monkeypatch.setattr(benchmark_replay, "run_workload_eval", fake_run_workload_eval)

        benchmark_replay.main(["--workload", "workload.json", "--assistant-type", "carmenta"])

        assert captured["parser_kwargs"]["prog"] == "benchmark-replay"
        assert captured["run_kwargs"]["run_mode"] == "benchmark-replay"
        assert captured["run_kwargs"]["include_benchmark_manifest"] is True
        assert captured["run_kwargs"]["show_benchmark_profile"] is True

    def test_shared_replay_passes_benchmark_metadata_to_pipeline(self, tmp_path, monkeypatch):
        shared = self._load_script_module("_shared.py", "shared_replay_module")
        workload_path = tmp_path / "workload.json"
        workload_path.write_text(
            json.dumps(
                {
                    "metadata": {
                        "benchmark_profile_id": "p123",
                        "answer_bank_version": "bank-v2",
                    }
                }
            ),
            encoding="utf-8",
        )

        import miletalk.configs as cfg

        captured = {}
        monkeypatch.setattr(cfg, "OUTPUT_BASE_DIR", tmp_path, raising=False)
        monkeypatch.setattr(shared, "resolve_workload_path", lambda path: workload_path)
        monkeypatch.setattr(
            shared,
            "resolve_assistant",
            lambda args: (SimpleNamespace(value="carmenta"), {"kind": "dummy"}, None),
        )

        def fake_run_pipeline(**kwargs):
            captured.update(kwargs)

        monkeypatch.setattr(shared, "run_pipeline", fake_run_pipeline)

        shared.run_workload_eval(
            argparse.Namespace(workload=str(workload_path), assistant_type="carmenta"),
            run_mode="benchmark-replay",
            include_benchmark_manifest=True,
            show_benchmark_profile=True,
        )

        assert captured["run_mode"] == "benchmark-replay"
        assert captured["workload_path"] == str(workload_path)
        assert captured["benchmark_profile_id"] == "p123"
        assert captured["answer_bank_version"] == "bank-v2"


class TestBenchmarkGenerateProfilesCommand:
    def _load_benchmark_gen_module(self):
        scripts_dir = str(PROJECT_ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        spec = importlib.util.spec_from_file_location(
            "benchmark_gen_module",
            str(PROJECT_ROOT / "scripts" / "benchmark_generate_profiles.py"),
        )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module

    def test_append_uses_next_available_profile_id(self, tmp_path, monkeypatch):
        bm_gen = self._load_benchmark_gen_module()

        output_path = tmp_path / "profiles.yaml"
        output_path.write_text(
            "# header\n\n- id: p001\n  user_profile:\n    name: Existing User\n    gender: Male\n    home_address: 14 Garrowby Boulevard, Bramleigh\n    metadata: {}\n  tags: [fuel]\n",
            encoding="utf-8",
        )

        from miletalk.core.models import UserProfile
        profile_generator_mod = importlib.import_module("miletalk.evaluation.workload_build.profile_generator")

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

        args = argparse.Namespace(count=1, output=str(output_path), append=True, persona_hub=False)
        bm_gen.cmd_benchmark_generate_profiles(args)

        content = output_path.read_text(encoding="utf-8")
        assert "- id: p001" in content
        assert "- id: p002" in content
        assert content.count("- id: p001") == 1

    def test_diversity_hint_is_passed_to_generate_profile(self, tmp_path, monkeypatch):
        """Every call to generate_profile should pass a non-empty diversity_hint."""
        bm_gen = self._load_benchmark_gen_module()

        output_path = tmp_path / "profiles.yaml"
        from miletalk.core.models import UserProfile
        profile_generator_mod = importlib.import_module("miletalk.evaluation.workload_build.profile_generator")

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

        args = argparse.Namespace(count=3, output=str(output_path), append=False, persona_hub=False)
        bm_gen.cmd_benchmark_generate_profiles(args)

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
    def _load_shared_module(self):
        scripts_dir = str(PROJECT_ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        spec = importlib.util.spec_from_file_location(
            "shared_module",
            str(PROJECT_ROOT / "scripts" / "_shared.py"),
        )
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        return module

    def test_build_path_creates_prompt_callback_factory_by_default(self, tmp_path, monkeypatch):
        shared = self._load_shared_module()

        import miletalk.configs as cfg
        import miletalk.evaluation.workload_build.builder as workload_builder_mod
        from miletalk.presentation.output_manager import PromptLoggingCallbackFactory

        monkeypatch.setattr(shared, "load_user_profile", lambda benchmark_profile_id=None: object())
        monkeypatch.setattr(shared, "init_profiling", lambda output_dir: None)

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

        shared.build_workload_three_stage(
            output_manager=DummyOutputManager(),
            benchmark_profile_id="p008",
        )

        assert isinstance(captured["callback_factory"], PromptLoggingCallbackFactory)
        assert captured["callback_factory"].enabled is True
