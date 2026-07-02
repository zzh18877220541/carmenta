#!/usr/bin/env python3
"""只生成冻结 workload（三阶段流水线），不跑助手。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse
import json
import webbrowser

from rich.panel import Panel
from _shared import console, build_workload_three_stage, apply_profile


def main():
    import miletalk.configs as cfg
    from miletalk.presentation.output_manager import OutputManager
    from miletalk.presentation.workload_report import save_workload_html, cli_summary

    parser = argparse.ArgumentParser(
        prog="build-workload",
        description="只生成冻结 workload（三阶段流水线），不跑助手",
        epilog=(
            "示例:\n"
            "  python scripts/build_workload.py --profile smoke\n"
            "  python scripts/build_workload.py --benchmark-profile p001 --profile smoke\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", type=str, default=None, help="workload profile (smoke/short-test/test/production)")
    parser.add_argument("--benchmark-profile", type=str, default=None, metavar="PROFILE_ID",
                        help="使用固定 benchmark profile（如 p001），指定后跳过 LLM 生成 profile")
    parser.add_argument("-o", "--open", action="store_true", help="生成后在浏览器打开 HTML 报告")
    args = parser.parse_args()

    if args.profile:
        apply_profile(args.profile)
    benchmark_profile_id = getattr(args, "benchmark_profile", None)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")

    body = f"profile: {getattr(cfg, 'WORKLOAD_PROFILE', 'default')}"
    if benchmark_profile_id:
        body += f"\nbenchmark profile: {benchmark_profile_id}"
    body += f"\n天数: {cfg.DAY_COUNT}\n输出: {output_manager.output_dir}"
    console.print(Panel(body, title="[bold]build-workload[/]", subtitle="三阶段冻结 workload 生成", border_style="blue"))

    build_workload_three_stage(
        output_manager=output_manager,
        benchmark_profile_id=benchmark_profile_id,
    )

    workload_file = output_manager.output_dir / "workload.json"
    if workload_file.exists():
        data = json.loads(workload_file.read_text(encoding="utf-8"))
        cli_summary(data, str(workload_file))
        html_path = workload_file.with_name("workload.html")
        save_workload_html(data, html_path, source_path=str(workload_file))
        print(f"  HTML 报告: {html_path}")
        if getattr(args, "open", False):
            webbrowser.open(f"file://{html_path.resolve()}")
    else:
        print(f"\n[build-workload] 未生成 workload.json，输出目录: {output_manager.output_dir}")


if __name__ == "__main__":
    main()
