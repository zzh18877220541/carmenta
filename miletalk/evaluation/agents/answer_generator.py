"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.answer_generator.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.answer_generator directly.
"""

from miletalk.evaluation.workload_build.answer_generator import (  # noqa: F401
    answer_generator,
    AnswerGeneratorAgent,
)
