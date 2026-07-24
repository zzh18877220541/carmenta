"""Independent oracle assistant baseline.

The oracle reads the current case's compiled ground truth from
``AssistantContext.metadata``. It is an explicit upper-bound baseline and does
not maintain memory.
"""
from __future__ import annotations

from datetime import datetime

from miletalk.assistants.interface import AssistantContext, AssistantInterface, AssistantResponse


class OracleAssistant(AssistantInterface):
    """Answer directly from runtime-injected current-case truth."""

    @property
    def assistant_type(self) -> str:
        return "oracle"

    @property
    def supports_memory_operations(self) -> bool:
        return False

    @property
    def has_internal_memory(self) -> bool:
        return False

    @property
    def has_internal_tools(self) -> bool:
        return False

    def respond(
        self,
        user_input: str,
        context: AssistantContext,
        callbacks: list = None,
        formatter=None,
    ) -> AssistantResponse:
        oracle_truth = (context.metadata or {}).get("oracle_ground_truth") or ""
        if oracle_truth:
            text = f"Oracle answer: {oracle_truth}"
        else:
            text = "Oracle answer unavailable for this turn."

        return AssistantResponse(
            text=text,
            metadata={
                "oracle_mode": (context.metadata or {}).get("oracle_mode", "current_case_truth"),
                "oracle_answer_spec_ids": (context.metadata or {}).get("oracle_answer_spec_ids", []),
                "oracle_generated_at": datetime.now().isoformat(),
            },
        )

