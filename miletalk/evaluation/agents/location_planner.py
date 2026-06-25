"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.location_planner.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.location_planner directly.
"""

from miletalk.evaluation.workload_build.location_planner import (  # noqa: F401
    LocationPlannerAgent,
    get_location_planner,
)
