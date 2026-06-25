"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.testcase_allocator.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.testcase_allocator directly.
"""

from miletalk.evaluation.workload_build.testcase_allocator import *  # noqa: F401,F403
from miletalk.evaluation.workload_build.testcase_allocator import (  # noqa: F401
    TestCaseAllocator,
    TestAssignment,
)
