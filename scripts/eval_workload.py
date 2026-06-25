#!/usr/bin/env python3
"""基于现成 workload 回放某个助手。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from _shared import build_workload_eval_parser, run_workload_eval


def main(argv: list[str] | None = None) -> None:
    parser = build_workload_eval_parser()
    args = parser.parse_args(argv)
    run_workload_eval(args)


if __name__ == "__main__":
    main()
