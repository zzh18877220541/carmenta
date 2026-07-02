#!/usr/bin/env python3
"""Offline rescore an existing benchmark replay run using its reviews.json."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.evaluation.cases.resolver import (
    clear_schedule_test_bindings_registry,
    clear_test_chains_registry,
    restore_compat_test_bindings_for_session,
    set_test_chains_registry,
)
from miletalk.evaluation.review.scoring import CaseScore, MileTalkScorer, ScoringReport
from miletalk.evaluation.workload import WorkloadBundle


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_workload_path(run_dir: Path, workload: Optional[Path]) -> Path:
    if workload is not None:
        path = workload if workload.is_absolute() else PROJECT_ROOT / workload
        if not path.is_file():
            raise FileNotFoundError(f"workload not found: {path}")
        return path

    manifest_path = run_dir / "run_manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(
            f"{manifest_path} is missing; pass --workload explicitly"
        )
    manifest = _load_json(manifest_path)
    manifest_workload = manifest.get("workload_path")
    if not manifest_workload:
        raise ValueError(f"{manifest_path} does not contain workload_path")
    path = Path(manifest_workload)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    if not path.is_file():
        raise FileNotFoundError(f"workload not found: {path}")
    return path


def rescore_run(run_dir: Path, workload_path: Path) -> tuple[ScoringReport, list[CaseScore]]:
    run_dir = Path(run_dir)
    workload_path = Path(workload_path)
    reviews_path = run_dir / "reviews.json"
    if not reviews_path.is_file():
        raise FileNotFoundError(f"reviews not found: {reviews_path}")

    reviews_data = _load_json(reviews_path)
    review_by_session = {
        item.get("session_id"): item
        for item in reviews_data.get("sessions", [])
        if item.get("session_id") is not None
    }

    bundle = WorkloadBundle.load(workload_path)
    scorer = MileTalkScorer()
    scores: list[CaseScore] = []

    clear_schedule_test_bindings_registry()
    clear_test_chains_registry()
    try:
        set_test_chains_registry(list(getattr(bundle, "test_chains", []) or []))
        for entry in bundle.scripts:
            script = entry.to_script()
            restore_compat_test_bindings_for_session(script, entry.session_id)
            scores.extend(
                scorer.score_session_cases(
                    entry.session_id,
                    script,
                    review_by_session.get(entry.session_id),
                )
            )
        return scorer.aggregate(scores), scores
    finally:
        clear_schedule_test_bindings_registry()
        clear_test_chains_registry()


def write_rescore_artifacts(
    output_dir: Path,
    report: ScoringReport,
    scores: list[CaseScore],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_data = report.model_dump(mode="json")
    scores_data = [score.model_dump(mode="json") for score in scores]
    annotations = [
        {
            "case_id": score.get("case_id"),
            "primary_capability": score.get("primary_capability"),
            "primary_case_type": score.get("primary_case_type"),
            "content_tags": score.get("content_tags", []),
            "difficulty_tags": score.get("difficulty_tags", []),
            "scoring_dimensions": score.get("scoring_dimensions", []),
            "trigger_session_id": score.get("trigger_session_id"),
            "supporting_session_ids": score.get("supporting_session_ids", []),
        }
        for score in scores_data
    ]
    (output_dir / "scoring_report.json").write_text(
        json.dumps(report_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (output_dir / "case_scores.json").write_text(
        json.dumps(scores_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (output_dir / "case_annotations.json").write_text(
        json.dumps(annotations, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Offline rescore an existing benchmark run from reviews.json and workload.json",
    )
    parser.add_argument("--run", required=True, type=Path, help="run directory containing reviews.json")
    parser.add_argument("--workload", type=Path, default=None, help="workload.json path; defaults to run_manifest workload_path")
    parser.add_argument("--output-dir", type=Path, default=None, help="optional directory for regenerated scoring artifacts")
    return parser


def main(argv: Optional[list[str]] = None) -> None:
    args = build_parser().parse_args(argv)
    run_dir = args.run if args.run.is_absolute() else PROJECT_ROOT / args.run
    workload_path = resolve_workload_path(run_dir, args.workload)
    report, scores = rescore_run(run_dir, workload_path)

    print(json.dumps({
        "run": str(run_dir),
        "workload": str(workload_path),
        "case_count": len(scores),
        "missing_capabilities": report.missing_capabilities,
        "coverage_complete": report.coverage_complete,
        "overall_score": report.overall_score,
        "capability_case_counts": {
            cap: result.case_count
            for cap, result in report.capability_scores.items()
        },
    }, indent=2, ensure_ascii=False))

    if args.output_dir is not None:
        output_dir = args.output_dir if args.output_dir.is_absolute() else PROJECT_ROOT / args.output_dir
        write_rescore_artifacts(output_dir, report, scores)
        print(f"wrote: {output_dir}")


if __name__ == "__main__":
    main()
