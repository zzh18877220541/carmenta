"""
CLI 契约测试 — 验证 run_eval.py 的子命令解析和参数互斥。

不会真正启动 pipeline，只测 argparse 层。
"""
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RUN_EVAL = str(PROJECT_ROOT / "scripts" / "run_eval.py")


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
        assert "live-eval" in r.stdout
        assert "resume" in r.stdout
        assert "replay" in r.stdout
        assert "batch-eval" in r.stdout
        assert "compare" in r.stdout

    def test_build_workload_help(self):
        r = _run(["build-workload", "--help"])
        assert "--profile" in r.stdout

    def test_eval_help(self):
        r = _run(["eval", "--help"])
        assert "--workload" in r.stdout
        assert "--assistant-type" in r.stdout

    def test_replay_help(self):
        r = _run(["replay", "--help"])
        assert "--checkpoint" in r.stdout
        assert "--session" in r.stdout
        assert "--turn" in r.stdout

    def test_batch_eval_help(self):
        r = _run(["batch-eval", "--help"])
        assert "--workload" in r.stdout
        assert "--assistants" in r.stdout


class TestRequiredArgs:
    def test_eval_requires_workload(self):
        r = _run(["eval"], expect_ok=False)
        assert r.returncode != 0
        assert "workload" in r.stderr.lower() or "required" in r.stderr.lower()

    def test_replay_requires_checkpoint(self):
        r = _run(["replay", "--session", "1", "--turn", "1"], expect_ok=False)
        assert r.returncode != 0

    def test_replay_requires_session_and_turn(self):
        r = _run(["replay", "--checkpoint", "/tmp/fake.json"], expect_ok=False)
        assert r.returncode != 0

    def test_no_subcommand_fails(self):
        r = _run([], expect_ok=False)
        assert r.returncode != 0


class TestNoLegacyFlags:
    def test_no_benchmark_flag(self):
        r = _run(["eval", "--benchmark", "/tmp/fake.json"], expect_ok=False)
        assert r.returncode != 0
