"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.builder.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.builder directly.
"""

from miletalk.evaluation.workload_build.builder import *  # noqa: F401,F403
from miletalk.evaluation.workload_build.builder import build_workload  # noqa: F401
