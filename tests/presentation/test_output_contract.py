"""
输出契约测试 — 验证 OutputManager 的目录结构和 run_manifest。
"""
import json
from pathlib import Path

import pytest

from miletalk.presentation.output_manager import OutputManager


class TestOutputDirectoryLayout:
    def test_run_mode_creates_under_runs(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="run")
        assert "/runs/" in str(om.output_dir)
        assert om.output_dir.exists()

    def test_workload_mode_creates_under_workloads(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="workload")
        assert "/workloads/" in str(om.output_dir)
        assert om.output_dir.exists()

    def test_default_mode_is_run(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path))
        assert "/runs/" in str(om.output_dir)

    def test_agents_subdirs_created(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="run")
        assert (om.output_dir / "agents").exists()


class TestRunManifest:
    def test_save_run_manifest(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="run")
        manifest_path = om.save_run_manifest(
            run_mode="eval",
            assistant_type="mem0",
            workload_path="/some/workload.json",
        )
        assert manifest_path.exists()
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data["mode"] == "eval"
        assert data["assistant_type"] == "mem0"
        assert data["workload_path"] == "/some/workload.json"
        assert "run_id" in data
        assert "started_at" in data

    def test_manifest_without_optional_fields(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="run")
        manifest_path = om.save_run_manifest(run_mode="live-eval", assistant_type="carmenta")
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data.get("workload_path") is None
        assert data.get("checkpoint_parent") is None

    def test_manifest_with_benchmark_fields(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="run")
        manifest_path = om.save_run_manifest(
            run_mode="benchmark-build",
            assistant_type="carmenta",
            workload_path="/some/workload.json",
            config_snapshot={"number_of_groups": 5},
            benchmark_profile_id="p001",
            answer_bank_version="test-bank-v1",
        )
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data["mode"] == "benchmark-build"
        assert data["benchmark_profile_id"] == "p001"
        assert data["answer_bank_version"] == "test-bank-v1"

    def test_update_run_manifest_preserves_start_and_records_failure(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="run")
        manifest_path = om.save_run_manifest(
            run_mode="benchmark-replay",
            assistant_type="carmenta",
            workload_path="/some/workload.json",
        )
        started_at = json.loads(manifest_path.read_text(encoding="utf-8"))["started_at"]

        om.update_run_manifest(
            status="failed_partial",
            completed_sessions=1,
            total_sessions=5,
            failed_session_id=2,
            last_turn_id=3,
            error={"type": "AuthenticationError", "message": "quota exhausted"},
            scoring_written=True,
        )
        om.save_error_report(
            {
                "status": "failed_partial",
                "error": {"type": "AuthenticationError", "message": "quota exhausted"},
            }
        )

        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data["started_at"] == started_at
        assert data["status"] == "failed_partial"
        assert data["completed_sessions"] == 1
        assert data["total_sessions"] == 5
        assert data["failed_session_id"] == 2
        assert data["last_turn_id"] == 3
        assert data["error"]["type"] == "AuthenticationError"
        assert data["scoring_written"] is True
        assert "ended_at" in data
        assert (om.output_dir / "error.json").exists()


class TestWorkloadFile:
    def test_workload_file_property(self, tmp_path: Path):
        om = OutputManager(base_dir=str(tmp_path), mode="workload")
        assert om.workload_file.name == "workload.json"
