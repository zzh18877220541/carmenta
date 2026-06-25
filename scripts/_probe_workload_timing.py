#!/usr/bin/env python3
"""build-workload 耗时瓶颈探针：monkey-patch 各 LLM 调用点打点计时。

跑 smoke profile（3 天），输出每个 session 各阶段耗时分布。
用法: .venv/bin/python scripts/_probe_workload_timing.py --profile smoke
"""
import sys
import time
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse
from dotenv import load_dotenv
load_dotenv()

stats = defaultdict(lambda: {"count": 0, "total": 0.0, "max": 0.0})


def _wrap_method(obj, label, method_name):
    """包裹实例的普通方法，记录耗时。"""
    orig = getattr(obj, method_name)

    def timed(*args, **kwargs):
        t0 = time.perf_counter()
        try:
            return orig(*args, **kwargs)
        finally:
            dt = time.perf_counter() - t0
            s = stats[label]
            s["count"] += 1
            s["total"] += dt
            if dt > s["max"]:
                s["max"] = dt

    setattr(obj, method_name, timed)


def install_probes():
    import sys as _sys
    import miletalk.evaluation.workload_build.screenwriter  # noqa
    import miletalk.evaluation.workload_build.location_planner  # noqa
    import miletalk.evaluation.workload_build.profile_generator  # noqa
    import miletalk.evaluation.agents.scenario_validator  # noqa

    sw_mod = _sys.modules["miletalk.evaluation.workload_build.screenwriter"]
    _wrap_method(sw_mod.screenwriter, "screenwriter.generate_script", "generate_script")

    from miletalk.evaluation.workload_build.location_planner import get_location_planner
    _wrap_method(get_location_planner(), "location_planner.plan_locations", "plan_locations")

    sv_mod = _sys.modules["miletalk.evaluation.agents.scenario_validator"]
    _wrap_method(sv_mod.scenario_validator, "scenario_validator.validate", "validate")

    pg_mod = _sys.modules["miletalk.evaluation.workload_build.profile_generator"]
    _wrap_method(pg_mod.profile_generator, "profile_generator.generate_profile", "generate_profile")

    # 非 LLM 但可能耗时：route prefill
    from miletalk.evaluation.pipeline import helpers as h_mod
    _wrap_method(h_mod, "helpers._prefill_route_for_script", "_prefill_route_for_script")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", default="smoke")
    args = parser.parse_args()

    import miletalk.configs as cfg
    from _shared import build_workload_three_stage, apply_profile
    from miletalk.presentation.output_manager import OutputManager

    if args.profile:
        apply_profile(args.profile)

    install_probes()

    t0 = time.perf_counter()
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")
    build_workload_three_stage(
        output_manager=output_manager,
    )
    total = time.perf_counter() - t0

    print("\n" + "=" * 60)
    print(f"TOTAL build time: {total:.2f}s")
    print("=" * 60)
    rows = sorted(stats.items(), key=lambda kv: -kv[1]["total"])
    print(f"{'stage':<32} {'count':>6} {'total':>10} {'avg':>8} {'max':>8}")
    for label, s in rows:
        avg = s["total"] / s["count"] if s["count"] else 0
        print(f"{label:<32} {s['count']:>6} {s['total']:>9.2f}s {avg:>7.2f}s {s['max']:>7.2f}s")

    llm_total = sum(s["total"] for s in stats.values())
    print("-" * 60)
    print(f"LLM call total: {llm_total:.2f}s  ({llm_total/total*100:.1f}% of total)")
    print(f"Non-LLM time:    {total-llm_total:.2f}s  ({(total-llm_total)/total*100:.1f}% of total)")


if __name__ == "__main__":
    main()
