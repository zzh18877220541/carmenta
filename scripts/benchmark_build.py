#!/usr/bin/env python3
"""指定固定 profile 构建可复现 benchmark workload，可选自动审计。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse
import json
import webbrowser
from rich.panel import Panel

from _shared import console, build_workload_three_stage, apply_profile, run_benchmark_audit_on_file


def main():
    import miletalk.configs as cfg
    from miletalk.presentation.output_manager import OutputManager
    from miletalk.presentation.workload_report import save_workload_html, cli_summary

    parser = argparse.ArgumentParser(
        prog="benchmark-build",
        description="[Benchmark] 指定固定 profile 构建可复现 workload",
        epilog=(
            "示例:\n"
            "  python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit\n"
            "  python scripts/benchmark_build.py --benchmark-profile p001 --profile production --schedule-layout weekday-template\n"
        ),
        formatter_class=lambda prog: argparse.RawDescriptionHelpFormatter(prog, width=120),
    )
    parser.add_argument("--benchmark-profile", type=str, required=True, metavar="PROFILE_ID",
                        help="固定 benchmark profile ID（如 p001）")
    parser.add_argument("--profile", type=str, default=None,
                        help="workload scale profile (smoke/short-test/test/production)")
    parser.add_argument("--schedule-layout", type=str, default=None,
                        choices=["weekday-template", "legacy-flat"],
                        help="调度布局（默认使用 profile 配置）")
    parser.add_argument("--audit", action="store_true", help="构建完成后自动运行 BenchmarkAuditor")
    parser.add_argument("-o", "--open", action="store_true", help="生成后在浏览器打开 HTML 报告")
    args = parser.parse_args()

    if args.profile:
        apply_profile(args.profile)

    benchmark_profile_id = args.benchmark_profile
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")

    console.print(Panel(
        f"benchmark profile: {benchmark_profile_id}\n"
        f"scale profile: {getattr(cfg, 'WORKLOAD_PROFILE', 'default')}\n"
        f"天数: {cfg.DAY_COUNT}\n"
        f"schedule layout: {args.schedule_layout or cfg.SCHEDULE_LAYOUT}\n"
        f"输出: {output_manager.output_dir}",
        title="[bold]benchmark-build[/]", subtitle="构建可复现 benchmark workload", border_style="magenta",
    ))

    build_workload_three_stage(
        output_manager=output_manager,
        benchmark_profile_id=benchmark_profile_id,
        schedule_layout=args.schedule_layout,
    )

    workload_file = output_manager.output_dir / "workload.json"
    if not workload_file.exists():
        print(f"\n[benchmark-build] 未生成 workload.json，输出目录: {output_manager.output_dir}")
        return

    data = json.loads(workload_file.read_text(encoding="utf-8"))
    cli_summary(data, str(workload_file))

    html_path = workload_file.with_name("workload.html")
    save_workload_html(data, html_path, source_path=str(workload_file))
    print(f"  HTML 报告: {html_path}")

    if getattr(args, "audit", False):
        print("\n[benchmark-build] 运行 BenchmarkAuditor...")
        report = run_benchmark_audit_on_file(workload_file, output_dir=output_manager.output_dir)
        if not report.passed:
            print("\n[benchmark-build] 审计未通过，workload 不应作为成功 benchmark 产物使用。")
            sys.exit(2)

    if getattr(args, "open", False):
        webbrowser.open(f"file://{html_path.resolve()}")


if __name__ == "__main__":
    main()
