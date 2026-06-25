#!/usr/bin/env python3
"""
⚠️ run_eval.py 已拆分为独立脚本

请改用 run_all.py 作为统一入口，或直接调用对应的独立脚本：

  一键串联入口:
    python scripts/run_all.py benchmark --benchmark-profile p001 --assistant carmenta

  独立脚本:
    python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit
    python scripts/benchmark_replay.py --workload <path> --assistant-type carmenta
    python scripts/eval_workload.py --workload <path> --assistant-type carmenta
    python scripts/world_build.py --city all
    ...

查看完整列表: python scripts/run_all.py --help
"""
import sys

print(__doc__.strip())
sys.exit(1)
