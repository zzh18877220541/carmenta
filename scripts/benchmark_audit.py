#!/usr/bin/env python3
"""对已有 workload.json 运行 BenchmarkAuditor。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from _shared import run_benchmark_audit_on_file, resolve_workload_path


def main():
    parser = argparse.ArgumentParser(
        prog="benchmark-audit",
        description="[Benchmark] 对已有 workload.json 运行 BenchmarkAuditor",
        epilog=(
            "示例:\n"
            "  python scripts/benchmark_audit.py --workload output/workloads/<id>/workload.json\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    parser.add_argument("-o", "--output", type=str, default=None,
                        help="auditor report 输出目录（默认与 workload 同目录）")
    args = parser.parse_args()

    workload_path = resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    output_dir = Path(args.output) if args.output else workload_path.parent
    report = run_benchmark_audit_on_file(workload_path, output_dir=output_dir)
    if not report.passed:
        sys.exit(2)


if __name__ == "__main__":
    main()
