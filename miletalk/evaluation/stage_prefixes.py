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


SCHEDULE_SETUP_PREFIX = "schedule_setup:"
SCHEDULE_RECALL_PREFIX = "schedule_recall:"
# 旧前缀名称保留为常量，避免导入时报错；运行时不再将它们视为正式 contract
PRE_MEMORIES_PREFIX = "pre_memories:"
MEMORY_TOPIC_PREFIX = "memory_topic:"
PREFERENCE_SETUP_PREFIX = "preference_setup:"
PREFERENCE_RECALL_PREFIX = "preference_recall:"
PREFERENCE_UPDATE_PREFIX = "preference_update:"
PROCEDURAL_SETUP_PREFIX = "procedural_setup:"
PROCEDURAL_RECALL_EXPLICIT_PREFIX = "procedural_recall_explicit:"
PROCEDURAL_RECALL_IMPLICIT_PREFIX = "procedural_recall_implicit:"
PROCEDURAL_UPDATE_PREFIX = "procedural_update:"
REASONING_RECALL_PREFIX = "reasoning_recall:"
AVOIDANCE_PREFIX = "avoidance:"

# 旧前缀别名，仅供向后兼容读取历史数据，新代码不应写出这些前缀
_LEGACY_PROCEDURAL_PREFIX = "procedural:"
_LEGACY_PROCEDURAL_IMPLICIT_PREFIX = "procedural_implicit:"
_LEGACY_MEMORY_UPDATE_PREFIX = "memory_update:"
_LEGACY_MEMORY_UPDATE_VERIFY_PREFIX = "memory_update_verify:"
_LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX = "procedural_explicit_recall:"
_LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX = "procedural_implicit_recall:"


ALL_STAGE_PREFIXES = {
    SCHEDULE_SETUP_PREFIX,
    SCHEDULE_RECALL_PREFIX,
    PREFERENCE_SETUP_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    PROCEDURAL_SETUP_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
    REASONING_RECALL_PREFIX,
    AVOIDANCE_PREFIX,
    # 向后兼容旧前缀
    _LEGACY_PROCEDURAL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_PREFIX,
    _LEGACY_MEMORY_UPDATE_PREFIX,
    _LEGACY_MEMORY_UPDATE_VERIFY_PREFIX,
    _LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX,
}


CONTRACT_STAGE_PREFIXES = {
    SCHEDULE_SETUP_PREFIX,
    SCHEDULE_RECALL_PREFIX,
    PREFERENCE_SETUP_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    PROCEDURAL_SETUP_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
    REASONING_RECALL_PREFIX,
    AVOIDANCE_PREFIX,
}


STAGE_PREFIX_SPECS = {
    SCHEDULE_SETUP_PREFIX: StagePrefixSpec(
        prefix=SCHEDULE_SETUP_PREFIX,
        captures_answers=True,
        capture_bucket="pre_memories",
    ),
    SCHEDULE_RECALL_PREFIX: StagePrefixSpec(
        prefix=SCHEDULE_RECALL_PREFIX,
        is_trigger_stage=True,
    ),
    PREFERENCE_SETUP_PREFIX: StagePrefixSpec(
        prefix=PREFERENCE_SETUP_PREFIX,
        captures_answers=True,
        capture_bucket="preference",
    ),
    PREFERENCE_RECALL_PREFIX: StagePrefixSpec(
        prefix=PREFERENCE_RECALL_PREFIX,
        captures_answers=True,
        capture_bucket="preference",
        is_trigger_stage=True,
    ),
    PREFERENCE_UPDATE_PREFIX: StagePrefixSpec(
        prefix=PREFERENCE_UPDATE_PREFIX,
        captures_answers=True,
        capture_bucket="memory_update",
        is_trigger_stage=True,
    ),
    PROCEDURAL_SETUP_PREFIX: StagePrefixSpec(
        prefix=PROCEDURAL_SETUP_PREFIX,
        captures_answers=True,
        capture_bucket="procedural",
    ),
    PROCEDURAL_RECALL_EXPLICIT_PREFIX: StagePrefixSpec(
        prefix=PROCEDURAL_RECALL_EXPLICIT_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    PROCEDURAL_RECALL_IMPLICIT_PREFIX: StagePrefixSpec(
        prefix=PROCEDURAL_RECALL_IMPLICIT_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    PROCEDURAL_UPDATE_PREFIX: StagePrefixSpec(
        prefix=PROCEDURAL_UPDATE_PREFIX,
        captures_answers=True,
        capture_bucket="memory_update",
        is_trigger_stage=True,
    ),
    REASONING_RECALL_PREFIX: StagePrefixSpec(
        prefix=REASONING_RECALL_PREFIX,
        is_trigger_stage=True,
    ),
    AVOIDANCE_PREFIX: StagePrefixSpec(
        prefix=AVOIDANCE_PREFIX,
        is_trigger_stage=True,
    ),
    # 旧前缀路由到对应新 spec（向后兼容）
    _LEGACY_PROCEDURAL_PREFIX: StagePrefixSpec(
        prefix=_LEGACY_PROCEDURAL_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    _LEGACY_PROCEDURAL_IMPLICIT_PREFIX: StagePrefixSpec(
        prefix=_LEGACY_PROCEDURAL_IMPLICIT_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    _LEGACY_MEMORY_UPDATE_PREFIX: StagePrefixSpec(
        prefix=_LEGACY_MEMORY_UPDATE_PREFIX,
        captures_answers=True,
        capture_bucket="memory_update",
        is_trigger_stage=True,
    ),
    _LEGACY_MEMORY_UPDATE_VERIFY_PREFIX: StagePrefixSpec(
        prefix=_LEGACY_MEMORY_UPDATE_VERIFY_PREFIX,
        is_trigger_stage=True,
    ),
    _LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX: StagePrefixSpec(
        prefix=_LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
        is_trigger_stage=True,
    ),
    _LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX: StagePrefixSpec(
        prefix=_LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX,
        captures_answers=False,
        capture_bucket="procedural",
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
