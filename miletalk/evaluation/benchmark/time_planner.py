"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.time_planner.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.time_planner directly.
"""

from miletalk.evaluation.workload_build.time_planner import (  # noqa: F401
    benchmark_time_planner,
    BenchmarkTimePlanner,
)
