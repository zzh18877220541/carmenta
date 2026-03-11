#!/usr/bin/env python3
"""
Benchmark 可视化工具

将 benchmark.json 转换为 HTML 报告，并在终端输出结构化摘要。

用法：
    # 指定 benchmark.json 路径
    python scripts/view_benchmark.py output/2026-03-11-xx/benchmark.json

    # 指定输出目录（自动寻找其中的 benchmark.json）
    python scripts/view_benchmark.py output/2026-03-11-xx

    # 不带参数：使用 output/ 下最新的 benchmark.json
    python scripts/view_benchmark.py

    # 生成后自动在浏览器中打开
    python scripts/view_benchmark.py -o

    # 仅 CLI 摘要，不生成 HTML
    python scripts/view_benchmark.py --cli-only
"""
import argparse
import json
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from miletalk.presentation.benchmark_report import save_benchmark_html


SCHEDULE_TYPE_LABELS = {
    "standard": "Standard",
    "memory": "Memory",
    "pre": "Pre",
    "navigation": "Navigation",
    "avoidance": "Avoidance",
    "preference_reasoning": "Pref.Reasoning",
}

CAPABILITY_LABELS = {
    "C1": "精准检索",
    "C2": "时间/状态推理",
    "C3": "更新/版本管理",
    "C4": "归纳/抽象推理",
    "C5": "程序性学习",
    "C6": "主动服务",
    "C7": "校准/幻觉抵抗",
}


def find_latest_benchmark(output_base: Path):
    if not output_base.exists():
        return None
    candidates = sorted(
        output_base.glob("*/benchmark.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None


def cli_summary(data: dict, path: str):
    meta = data.get("metadata", {})
    config = meta.get("config", {})
    profile = data.get("user_profile", {})
    scripts = data.get("scripts", [])
    nav_facts = data.get("navigation_facts", [])
    world_fixtures = data.get("world_fixtures", [])
    answers = data.get("answers", {})

    total_fixtures = sum(len(swf.get("fixtures", [])) for swf in world_fixtures)
    answer_total = sum(len(v) for v in answers.values() if isinstance(v, list))

    print(f"\n{'='*60}")
    print(f"  BENCHMARK SUMMARY")
    print(f"{'='*60}")
    print(f"  文件: {path}")
    print(f"  版本: {meta.get('format_version', '?')}  |  创建: {meta.get('created_at', '?')[:19]}")
    print(f"  描述: {meta.get('description', '-')}")
    print(f"{'─'*60}")

    # User Profile
    name = profile.get("name", "?")
    gender = profile.get("gender", "")
    age = profile.get("age", "")
    city = profile.get("city", "")
    car = profile.get("car_model", "")
    print(f"  用户: {name} ({gender}, {age}岁)  城市: {city}  车型: {car}")
    print(f"{'─'*60}")

    # Overall stats
    print(f"  Scripts: {len(scripts)}  |  Ground Truth: {answer_total}  |  Nav Facts: {len(nav_facts)}  |  Fixtures: {total_fixtures}")
    print()

    # Schedule type distribution
    type_counts = {}
    for entry in scripts:
        st = entry.get("script_json", {}).get("schedule", {}).get("schedule_type", "?")
        type_counts[st] = type_counts.get(st, 0) + 1

    print("  Schedule 类型分布:")
    for st in sorted(type_counts, key=lambda x: type_counts[x], reverse=True):
        label = SCHEDULE_TYPE_LABELS.get(st, st)
        bar_len = int(type_counts[st] / len(scripts) * 30) if scripts else 0
        pct = f"{type_counts[st] / len(scripts) * 100:.0f}%" if scripts else "0%"
        print(f"    {label:<20s} {'█' * bar_len}{'░' * (30 - bar_len)} {type_counts[st]:>3d} ({pct})")

    # Capability distribution
    cap_counts = {}
    for entry in scripts:
        cm = entry.get("script_json", {}).get("case_metadata") or {}
        cap = cm.get("primary_capability", "")
        if cap:
            cap_counts[cap] = cap_counts.get(cap, 0) + 1

    if cap_counts:
        print()
        print("  能力维度分布:")
        for cap in sorted(cap_counts):
            label = CAPABILITY_LABELS.get(cap, cap)
            print(f"    {cap} {label:<16s} {cap_counts[cap]:>3d}")

    # Answer breakdown
    if answers:
        print()
        print("  Ground Truth 分布:")
        for cat, items in answers.items():
            if isinstance(items, list) and items:
                print(f"    {cat:<20s} {len(items):>3d}")

    # Per-script table
    print()
    print(f"  {'─'*60}")
    print(f"  {'#':<4s} {'Type':<18s} {'Scenario':<22s} {'Cap':<4s} {'Stages':<7s} {'Topics'}")
    print(f"  {'─'*60}")
    for entry in scripts:
        sid = entry.get("session_id", "?")
        sj = entry.get("script_json", {})
        sched = sj.get("schedule", {})
        st = sched.get("schedule_type", "?")
        scenario = sched.get("scenario", {}).get("name", "?")
        cm = sj.get("case_metadata") or {}
        cap = cm.get("primary_capability", "")
        stages = sj.get("stages", [])
        topics = sj.get("topics", [])
        label = SCHEDULE_TYPE_LABELS.get(st, st)

        scenario_short = scenario[:20] + ".." if len(scenario) > 22 else scenario
        topics_str = ", ".join(topics[:3])
        if len(topics) > 3:
            topics_str += f" +{len(topics)-3}"

        print(f"  {sid:<4} {label:<18s} {scenario_short:<22s} {cap:<4s} {len(stages):<7d} {topics_str}")

    print(f"  {'─'*60}")
    print()


def main():
    parser = argparse.ArgumentParser(description="查看 benchmark.json 的结构化摘要和 HTML 报告")
    parser.add_argument("path", nargs="?", default=None, help="benchmark.json 路径或其所在目录")
    parser.add_argument("-o", "--open", action="store_true", help="生成 HTML 后在浏览器中打开")
    parser.add_argument("--cli-only", action="store_true", help="仅输出 CLI 摘要，不生成 HTML")
    parser.add_argument("--output-dir", default="output", help="输出基础目录（默认: output）")
    args = parser.parse_args()

    output_base = project_root / args.output_dir

    target = None
    if args.path:
        p = Path(args.path)
        if not p.is_absolute():
            p = project_root / p
        if p.is_file():
            target = p
        elif p.is_dir():
            target = p / "benchmark.json"
        else:
            print(f"错误: 路径不存在 {args.path}")
            sys.exit(1)
    else:
        target = find_latest_benchmark(output_base)
        if target is None:
            print(f"错误: 在 {output_base} 下未找到 benchmark.json")
            sys.exit(1)
        print(f"使用最新的 benchmark: {target.parent.name}/")

    if not target.exists():
        print(f"错误: 文件不存在 {target}")
        sys.exit(1)

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"错误: JSON 解析失败 {target}: {e}")
        sys.exit(1)

    cli_summary(data, str(target))

    if not args.cli_only:
        html_path = target.with_name("benchmark.html")
        save_benchmark_html(data, html_path, source_path=str(target))
        print(f"  ✓ HTML 报告: {html_path}")

        if args.open:
            import webbrowser
            webbrowser.open(f"file://{html_path.resolve()}")


if __name__ == "__main__":
    main()
