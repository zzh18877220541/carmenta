"""
Internationalization (i18n) module — manages hard-coded LLM/user-facing strings.

Usage: from miletalk.i18n import t; t("wake_word")
"""
from __future__ import annotations

from typing import Any

_STRINGS: dict[str, Any] = {
    # ---------- General ----------
    "none_value": "N/A",
    "unknown": "Unknown",
    "unknown_location": "Unknown location",
    "current_location": "Current location",
    "wake_word": "Hey Mibi.",
    "no_memory": "No relevant memories",
    "error_prefix": "Sorry, I encountered an issue: ",
    "no_available_tools": "(No tools available)",
    "no_available_skills": "(No skills available)",

    # ---------- Tool related ----------
    "unknown_tool": "Unknown tool",
    "tool_exec_error": "Tool execution error",
    "tool_exec_failed": "Tool execution failed",
    "error_unknown_tool": "Error: Unknown tool",
    "error_skill_no_tools": "Error: Skill '{name}' has no available tools",

    # ---------- Memory recall context (carmenta/assistant.py) ----------
    "recall_needs_user_info": "Whether to ask user for information",
    "recall_missing_info": "Missing information",
    "recall_has_reminder": "Whether there is a memory reminder",
    "recall_reminder_content": "Reminder content",

    # ---------- Navigation time expressions (scheduler.py) ----------
    "nav_time_expressions": {
        1: ["yesterday"],
        2: ["the day before yesterday"],
        3: ["three days ago"],
        4: ["four days ago"],
        5: ["five days ago"],
        6: ["six days ago"],
        7: ["last week"],
    },
    "nav_time_fallback": "{n} days ago",

    # ---------- False memory templates (scheduler.py) ----------
    "false_memories": [
        {"description": "the National Day travel plan we discussed before", "category": "schedule"},
        {"description": "the weekend hiking plan mentioned last time", "category": "schedule"},
        {"description": "the birthday party we agreed on before", "category": "schedule"},
        {"description": "the job change discussed last time", "category": "schedule"},
        {"description": "the piano lessons plan mentioned before", "category": "schedule"},
        {"description": "the user said they like matcha lattes", "category": "preference"},
        {"description": "the user mentioned they really hate jazz music", "category": "preference"},
        {"description": "the user said they are allergic to seafood", "category": "preference"},
        {"description": "the Japanese restaurant visited last week", "category": "navigation"},
        {"description": "the gym visited the day before yesterday", "category": "navigation"},
    ],

    # ---------- Address types (profile_generator.py) ----------
    "addr_residential": "Residential",
    "addr_office": "Office",
    "addr_child_school": "Child's {school_type}",
    "addr_hometown": "Hometown",

    # ---------- Occupation filter (profile_generator.py) ----------
    "no_job_values": ["Unemployed", "Retired", "Freelancer"],

    # ---------- Conversation role labels (profile_generator.py) ----------
    "speaker_user": "User",
    "speaker_assistant": "Assistant",

    # ---------- RAG vector store labels (rag/server.py) ----------
    "rag_user_prefix": "User",
    "rag_assistant_prefix": "Assistant",
    "rag_context_header": "Relevant conversation history (for reference)",

    # ---------- Letta memory blocks (letta/server.py) ----------
    "letta_human_block": "User ID: {user_id}. This is a car owner using the in-car assistant.",
    "letta_no_text": "(Letta returned no text response)",
    "letta_session_end": "Session ended",
    "letta_time_prefix": "Current time",

    # ---------- Session summary ----------
    "session_summary": "This session had {turns} conversation turns",
}


def t(key: str, **kwargs) -> Any:
    """Look up an i18n string; supports format kwargs."""
    value = _STRINGS.get(key)
    if value is None:
        return key
    if isinstance(value, str) and kwargs:
        return value.format(**kwargs)
    return value
