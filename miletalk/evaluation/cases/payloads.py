"""Structured case payload resolvers.

These helpers are shared by workload build, replay runtime, reviewer, and
live/debug compatibility paths. They live with case ownership so runtime
code does not import build-time screenwriter internals.
"""
from __future__ import annotations

from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from miletalk.core.models import ScriptSchedule


def _resolve_avoidance_payload(schedule: "ScriptSchedule") -> Optional[dict]:
    """Resolve avoidance case_payload from the runtime test-binding registry."""
    from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule

    for binding in get_schedule_test_bindings_for_schedule(schedule):
        if getattr(binding, "payload_kind", None) == "avoidance":
            payload = getattr(binding, "case_payload", None)
            if payload:
                return payload
    return None


def _resolve_reasoning_payload(schedule: "ScriptSchedule") -> Optional[dict]:
    """Resolve the primary reasoning case_payload from the runtime test-binding registry."""
    from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule

    for binding in get_schedule_test_bindings_for_schedule(schedule):
        if (
            getattr(binding, "payload_kind", None) == "reasoning"
            and getattr(binding, "is_primary", False)
        ):
            payload = getattr(binding, "case_payload", None)
            if payload:
                return payload
    return None
