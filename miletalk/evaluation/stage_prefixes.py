"""
Stage prefix 契约。

统一定义 Screenwriter prompt、AnswerStore、Reviewer、文档共同依赖的前缀集合。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class StagePrefixSpec:
    prefix: str
    captures_answers: bool = False
    capture_bucket: Optional[str] = None
    is_trigger_stage: bool = False


PRE_MEMORIES_PREFIX = "pre_memories:"
MEMORY_TOPIC_PREFIX = "memory_topic:"
PREFERENCE_PREFIX = "preference:"
PROCEDURAL_PREFIX = "procedural:"
PROCEDURAL_IMPLICIT_PREFIX = "procedural_implicit:"
MEMORY_UPDATE_PREFIX = "memory_update:"
MEMORY_UPDATE_VERIFY_PREFIX = "memory_update_verify:"
AVOIDANCE_PREFIX = "avoidance:"


ALL_STAGE_PREFIXES = {
    PRE_MEMORIES_PREFIX,
    MEMORY_TOPIC_PREFIX,
    PREFERENCE_PREFIX,
    PROCEDURAL_PREFIX,
    PROCEDURAL_IMPLICIT_PREFIX,
    MEMORY_UPDATE_PREFIX,
    MEMORY_UPDATE_VERIFY_PREFIX,
    AVOIDANCE_PREFIX,
}


CONTRACT_STAGE_PREFIXES = {
    PRE_MEMORIES_PREFIX,
    MEMORY_TOPIC_PREFIX,
    PREFERENCE_PREFIX,
    PROCEDURAL_PREFIX,
    PROCEDURAL_IMPLICIT_PREFIX,
    MEMORY_UPDATE_PREFIX,
    MEMORY_UPDATE_VERIFY_PREFIX,
    AVOIDANCE_PREFIX,
}


STAGE_PREFIX_SPECS = {
    PRE_MEMORIES_PREFIX: StagePrefixSpec(
        prefix=PRE_MEMORIES_PREFIX,
        captures_answers=True,
        capture_bucket="pre_memories",
    ),
    MEMORY_TOPIC_PREFIX: StagePrefixSpec(
        prefix=MEMORY_TOPIC_PREFIX,
        is_trigger_stage=True,
    ),
    PREFERENCE_PREFIX: StagePrefixSpec(
        prefix=PREFERENCE_PREFIX,
        captures_answers=True,
        capture_bucket="preference",
        is_trigger_stage=True,
    ),
    PROCEDURAL_PREFIX: StagePrefixSpec(
        prefix=PROCEDURAL_PREFIX,
        captures_answers=True,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    PROCEDURAL_IMPLICIT_PREFIX: StagePrefixSpec(
        prefix=PROCEDURAL_IMPLICIT_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    MEMORY_UPDATE_PREFIX: StagePrefixSpec(
        prefix=MEMORY_UPDATE_PREFIX,
        captures_answers=True,
        capture_bucket="memory_update",
        is_trigger_stage=True,
    ),
    MEMORY_UPDATE_VERIFY_PREFIX: StagePrefixSpec(
        prefix=MEMORY_UPDATE_VERIFY_PREFIX,
        is_trigger_stage=True,
    ),
    AVOIDANCE_PREFIX: StagePrefixSpec(
        prefix=AVOIDANCE_PREFIX,
        is_trigger_stage=True,
    ),
}


def starts_with_prefix(stage_description: str, prefix: str) -> bool:
    return stage_description.strip().startswith(prefix)


def match_stage_prefix(stage_description: str) -> Optional[StagePrefixSpec]:
    normalized = stage_description.strip()
    for prefix in ALL_STAGE_PREFIXES:
        if normalized.startswith(prefix):
            return STAGE_PREFIX_SPECS[prefix]
    return None
