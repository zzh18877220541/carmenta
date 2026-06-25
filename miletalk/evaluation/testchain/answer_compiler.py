"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.answer_compiler.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.answer_compiler directly.
"""

from miletalk.evaluation.workload_build.answer_compiler import *  # noqa: F401,F403
from miletalk.evaluation.workload_build.answer_compiler import (  # noqa: F401
    BenchmarkAnswerCompiler,
    get_benchmark_compiler,
)
