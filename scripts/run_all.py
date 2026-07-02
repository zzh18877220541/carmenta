#!/usr/bin/env python3
"""
MileTalk 一键串联脚本 — 按顺序执行多个评测步骤。

支持预定义 pipeline 和自定义步骤组合。

预定义 pipeline:
  benchmark       benchmark-build → benchmark-replay
  benchmark-full  benchmark-generate-profiles → benchmark-build → benchmark-replay

自定义步骤:
  --steps build,replay --benchmark-profile p001 --assistant carmenta

用法示例:
  # 快速 smoke 测试
  python scripts/run_all.py benchmark --benchmark-profile p001 --assistant carmenta --profile smoke

  # 全流程（含生成 profiles）
  python scripts/run_all.py benchmark-full --benchmark-profile p001 --assistant carmenta --profile smoke

  # 自定义步骤
  python scripts/run_all.py --steps build,replay --benchmark-profile p001 --assistant carmenta --profile smoke
"""
import argparse
import subprocess
import sys
import json
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def _script_path(name: str) -> str:
    return str(SCRIPTS_DIR / name)


def _step_build(args: argparse.Namespace) -> Path | None:
    cmd = [
        sys.executable, _script_path("benchmark_build.py"),
        "--benchmark-profile", args.benchmark_profile,
    ]
    if args.profile:
        cmd += ["--profile", args.profile]
    if args.schedule_layout:
        cmd += ["--schedule-layout", args.schedule_layout]
    if args.audit:
        cmd.append("--audit")

    result = subprocess.run(cmd, cwd=SCRIPTS_DIR.parent)
    if result.returncode != 0:
        print(f"[run_all] benchmark-build 失败 (exit={result.returncode})，终止 pipeline")
        sys.exit(result.returncode)

    # 自动发现最新的 workload 目录
    output_base = SCRIPTS_DIR.parent / "output" / "workloads"
    if not output_base.exists():
        print("[run_all] 未找到 output/workloads/ 目录")
        return None
    candidates = sorted(output_base.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
    if not candidates:
        print("[run_all] output/workloads/ 为空")
        return None
    return candidates[0]


def _step_replay(workload_dir: Path, args: argparse.Namespace):
    workload_file = workload_dir / "workload.json"
    if not workload_file.exists():
        print(f"[run_all] {workload_file} 不存在，跳过 replay")
        return

    cmd = [
        sys.executable, _script_path("benchmark_replay.py"),
        "--workload", str(workload_file),
        "--assistant-type", args.assistant,
    ]
    result = subprocess.run(cmd, cwd=SCRIPTS_DIR.parent)
    if result.returncode != 0:
        print(f"[run_all] benchmark-replay({args.assistant}) 失败 (exit={result.returncode})")


def _step_gen_profiles(args: argparse.Namespace):
    cmd = [
        sys.executable, _script_path("benchmark_generate_profiles.py"),
        "--count", str(args.profile_count),
    ]
    result = subprocess.run(cmd, cwd=SCRIPTS_DIR.parent)
    if result.returncode != 0:
        print(f"[run_all] benchmark-generate-profiles 失败 (exit={result.returncode})，终止 pipeline")
        sys.exit(result.returncode)


PIPELINES = {
    "benchmark": ["build", "replay"],
    "benchmark-full": ["gen-profiles", "build", "replay"],
}


def main():
    parser = argparse.ArgumentParser(
        prog="run-all",
        description="MileTalk 一键串联多个评测步骤",
        epilog=(
            "示例:\n"
            "  python scripts/run_all.py benchmark --benchmark-profile p001 --assistant carmenta\n"
            "  python scripts/run_all.py benchmark-full --benchmark-profile p001 --assistant carmenta\n"
            "  python scripts/run_all.py --steps build,replay --benchmark-profile p001 --assistant carmenta\n"
        ),
        formatter_class=lambda prog: argparse.RawDescriptionHelpFormatter(prog, width=120),
    )
    parser.add_argument("pipeline", nargs="?", type=str, default=None,
                        choices=list(PIPELINES.keys()),
                        help="预定义 pipeline 名称")
    parser.add_argument("--steps", type=str, default=None,
                        help="自定义步骤（逗号分隔），可选: gen-profiles,build,replay")
    parser.add_argument("--benchmark-profile", type=str, default="p001",
                        help="benchmark profile ID（默认 p001）")
    parser.add_argument("--assistant", type=str, default="carmenta",
                        help="助手类型（默认 carmenta）")
    parser.add_argument("--profile", type=str, default="smoke",
                        help="workload scale profile（默认 smoke；可用 short-test/test/production）")
    parser.add_argument("--schedule-layout", type=str, default=None,
                        choices=["weekday-template", "legacy-flat"],
                        help="调度布局（默认使用 profile 配置）")
    parser.add_argument("--profile-count", type=int, default=10,
                        help="benchmark-generate-profiles 的生成数量（默认 10）")
    parser.add_argument("--audit", action="store_true", help="benchmark-build 后自动审计")
    args = parser.parse_args()

    if args.pipeline:
        steps = PIPELINES[args.pipeline]
    elif args.steps:
        steps = [s.strip() for s in args.steps.split(",") if s.strip()]
    else:
        parser.print_help()
        sys.exit(1)

    print(f"[run_all] 步骤序列: {' → '.join(steps)}")
    print(f"[run_all] 参数: profile={args.benchmark_profile}, assistant={args.assistant}, scale={args.profile}")
    print()

    workload_dir: Path | None = None

    for step in steps:
        print(f"\n{'='*60}")
        print(f"  步骤: {step}")
        print(f"{'='*60}")

        if step == "gen-profiles":
            _step_gen_profiles(args)

        elif step == "build":
            workload_dir = _step_build(args)
            if workload_dir is None:
                sys.exit(1)
            print(f"  → workload 目录: {workload_dir}")

        elif step == "replay":
            if workload_dir is None:
                print("[run_all] 缺少 workload 目录（之前步骤未生成），尝试自动发现最新...")
                workload_dir = _step_build(args)
                if workload_dir is None:
                    sys.exit(1)
            _step_replay(workload_dir, args)

        else:
            print(f"[run_all] 未知步骤: {step}")
            sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  pipeline 完成 ✅")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
