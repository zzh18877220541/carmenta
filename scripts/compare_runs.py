#!/usr/bin/env python3
"""比较多个 run 的评测结果。"""
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def main():
    import argparse
    parser = argparse.ArgumentParser(
        prog="compare-runs",
        description="比较多个 run 的评测结果",
    )
    parser.add_argument("runs", nargs="+", help="要比较的 run 输出目录（多个）")
    args = parser.parse_args()

    run_dirs = [Path(p) for p in args.runs]
    results = []

    for d in run_dirs:
        reviews_file = d / "reviews.json" if d.is_dir() else d
        if not reviews_file.exists():
            print(f"  跳过 {d}: 未找到 reviews.json")
            continue

        data = json.loads(reviews_file.read_text(encoding="utf-8"))
        stats = data.get("overall_statistics", {})
        tool_stats = stats.get("tool_statistics", {})
        memory_stats = stats.get("memory_success_rates", {})
        scoring = d / "scoring_report.json" if d.is_dir() else None

        run_name = d.name if d.is_dir() else d.parent.name
        entry = {
            "run": run_name,
            "sessions": stats.get("total_sessions_reviewed", 0),
            "tool_accuracy": tool_stats.get("accuracy_rate", "N/A"),
        }
        for mem_type in ["schedule_recall", "preference_recall", "procedural_recall", "avoidance", "reasoning"]:
            ms = memory_stats.get(mem_type, {})
            entry[mem_type] = ms.get("rate", "N/A")

        if scoring and scoring.exists():
            sr = json.loads(scoring.read_text(encoding="utf-8"))
            entry["overall_score"] = sr.get("overall_score", "N/A")

        results.append(entry)

    if not results:
        print("未找到可比较的 run")
        sys.exit(1)

    print(f"\n{'='*80}")
    print(f"  COMPARISON ({len(results)} runs)")
    print(f"{'='*80}")

    header = f"{'Run':<25s} {'Sessions':>8s} {'Tool%':>7s} {'Schedule':>9s} {'Pref':>7s} {'Proc':>7s} {'Avoid':>7s} {'Reason':>7s}"
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r['run']:<25s} {r['sessions']:>8} {r['tool_accuracy']:>7s} "
            f"{r.get('schedule_recall', 'N/A'):>9s} {r.get('preference_recall', 'N/A'):>7s} "
            f"{r.get('procedural_recall', 'N/A'):>7s} {r.get('avoidance', 'N/A'):>7s} "
            f"{r.get('reasoning', 'N/A'):>7s}"
        )
    print()


if __name__ == "__main__":
    main()
