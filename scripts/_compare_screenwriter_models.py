#!/usr/bin/env python3
"""对比 screenwriter 用 DEEPSEEK vs GEMINI_FLASH_PREVIEW 的成功率与速度。

各跑 N 次 test profile，统计 contract mismatch 次数和耗时。
用法: .venv/bin/python scripts/_compare_screenwriter_models.py
"""
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from dotenv import load_dotenv
load_dotenv()

import miletalk.configs.llm as llm_cfg
from _shared import apply_profile, build_workload_three_stage
from miletalk.presentation.output_manager import OutputManager

MODELS = ["DEEPSEEK", "GEMINI_FLASH_PREVIEW"]
RUNS = 3


def run_once(model_name: str) -> dict:
    """用指定 model 重建 screenwriter 实例并跑一次 build。"""
    import miletalk.configs as cfg
    apply_profile("test")

    # 覆盖 screenwriter 的 model 配置并重建实例
    llm_cfg.AGENT_MODELS["screenwriter"] = model_name
    from miletalk.llm import get_llm
    from miletalk.configs import get_agent_model, get_agent_temperature
    from miletalk.evaluation.workload_build.screenwriter import ScreenwriterAgent

    other_kwargs = {"response_format": {"type": "json_object"}}
    sw_llm = get_llm(
        get_agent_model("screenwriter"),
        temperature=get_agent_temperature("screenwriter"),
        other_kwargs=other_kwargs,
    )
    import miletalk.evaluation.workload_build.screenwriter as sw_mod
    sw_mod.screenwriter = ScreenwriterAgent(sw_llm)
    # workload_builder 在调用时 import screenwriter，需确保拿到新实例
    import miletalk.evaluation.workload_build.builder as wb_mod
    # build_workload 内部 `from ... import screenwriter` 会重新拿模块属性
    # 但它是函数内 import，每次调用都重新取，所以模块级替换即可

    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")

    t0 = time.perf_counter()
    try:
        build_workload_three_stage(output_manager=output_manager)
        elapsed = time.perf_counter() - t0
        return {"ok": True, "elapsed": elapsed, "error": None}
    except Exception as e:
        elapsed = time.perf_counter() - t0
        err = str(e)
        is_mismatch = "contract mismatch" in err
        return {"ok": False, "elapsed": elapsed, "error": err[:200], "is_mismatch": is_mismatch}


def main():
    results = {}
    for model in MODELS:
        print(f"\n{'='*60}\n模型: {model}\n{'='*60}")
        results[model] = []
        for i in range(RUNS):
            print(f"\n--- run {i+1}/{RUNS} ---")
            r = run_once(model)
            status = "OK" if r["ok"] else f"FAIL({r.get('is_mismatch')})"
            print(f"  {status}  {r['elapsed']:.1f}s")
            if not r["ok"]:
                print(f"  {r['error']}")
            results[model].append(r)

    print(f"\n{'='*60}\n汇总\n{'='*60}")
    print(f"{'model':<28} {'pass':>6} {'fail':>6} {'avg_time':>10} {'rate':>8}")
    for model, runs in results.items():
        passed = sum(1 for r in runs if r["ok"])
        failed = len(runs) - passed
        times = [r["elapsed"] for r in runs if r["ok"]]
        avg = sum(times) / len(times) if times else 0
        rate = f"{passed}/{len(runs)}"
        print(f"{model:<28} {passed:>6} {failed:>6} {avg:>9.1f}s {rate:>8}")


if __name__ == "__main__":
    main()
