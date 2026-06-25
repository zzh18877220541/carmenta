#!/usr/bin/env python3
"""基于冻结 workload 回放，不依赖 answer bank。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from _shared import build_workload_eval_parser, run_workload_eval


def main(argv: list[str] | None = None) -> None:
    parser = build_workload_eval_parser(
        prog="benchmark-replay",
        description="[Benchmark] 基于冻结 workload 回放，不依赖 answer bank",
        epilog=(
            "示例:\n"
            "  python scripts/benchmark_replay.py --workload output/workloads/<id>/workload.json --assistant-type carmenta\n"
        ),
        assistant_help="助手类型（如 carmenta, mem0, rag 等）",
    )
    args = parser.parse_args(argv)
    run_workload_eval(
        args,
        run_mode="benchmark-replay",
        panel_title="[bold]benchmark-replay[/]",
        panel_subtitle="回放 benchmark workload",
        border_style="cyan",
        include_benchmark_manifest=True,
        show_benchmark_profile=True,
        show_isolated_runtime=False,
    )


if __name__ == "__main__":
    main()
