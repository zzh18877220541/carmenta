"""Backward-compat shim. Canonical location:
miletalk.evaluation.workload_build.screenwriter.

Re-exports during the build/runtime layering refactor. New code should
import from miletalk.evaluation.workload_build.screenwriter directly.
"""

from miletalk.evaluation.workload_build.screenwriter import *  # noqa: F401,F403
from miletalk.evaluation.workload_build.screenwriter import (  # noqa: F401
    screenwriter,
    ScreenwriterAgent,
    random_select_topics,
    SelectedTopics,
    _resolve_avoidance_payload,
    _resolve_reasoning_payload,
)
