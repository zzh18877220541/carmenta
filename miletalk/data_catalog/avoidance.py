"""Avoidance false-memory catalog and conflict checks."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable, List, Sequence, Tuple

import yaml

from miletalk.data_catalog.schemas import AvoidanceConflict, AvoidanceFalseMemory
from miletalk.evaluation.cases.answer_specs import (
    AvoidanceAnswerSpec,
    MemoryUpdateAnswerSpec,
    MemoryVerifyAnswerSpec,
    NavigationAnswerSpec,
    PreferenceAnswerSpec,
    ProceduralAnswerSpec,
    ReasoningAnswerSpec,
    ScheduleAnswerSpec,
)

_DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
_FALSE_MEMORY_PATH = _DATA_ROOT / "avoidance_false_memories.yaml"

_default_false_memories: list[AvoidanceFalseMemory] | None = None

TruthText = Tuple[str, str]

_STOPWORDS = {
    "a",
    "about",
    "again",
    "ago",
    "all",
    "an",
    "and",
    "are",
    "around",
    "at",
    "before",
    "for",
    "from",
    "have",
    "i",
    "in",
    "it",
    "last",
    "like",
    "made",
    "mentioned",
    "my",
    "of",
    "on",
    "our",
    "plan",
    "planned",
    "said",
    "the",
    "they",
    "this",
    "to",
    "user",
    "visited",
    "we",
    "with",
    "you",
}


def load_false_memories(path: Path | str = _FALSE_MEMORY_PATH) -> list[AvoidanceFalseMemory]:
    """Load and validate the static false-memory pool."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Avoidance false-memory catalog not found: {path}")
    with path.open(encoding="utf-8") as f:
        raw = yaml.safe_load(f) or []
    if not isinstance(raw, list):
        raise ValueError(f"Avoidance false-memory catalog must be a list: {path}")

    entries = [AvoidanceFalseMemory.model_validate(item) for item in raw]
    ids = [entry.id for entry in entries]
    duplicate_ids = sorted({entry_id for entry_id in ids if ids.count(entry_id) > 1})
    if duplicate_ids:
        raise ValueError(f"Duplicate avoidance false-memory ids: {', '.join(duplicate_ids)}")
    return entries


def get_false_memories(*, validate_conflicts: bool = False) -> list[AvoidanceFalseMemory]:
    """Return the default false-memory pool, optionally fail-fast on truth conflicts."""
    global _default_false_memories
    if _default_false_memories is None:
        _default_false_memories = load_false_memories()
    entries = list(_default_false_memories)
    if validate_conflicts:
        assert_no_false_memory_conflicts(entries, collect_benchmark_truth_texts())
    return entries


def find_false_memory_by_description(description: str) -> AvoidanceFalseMemory | None:
    normalized_description = _normalize_phrase(description)
    for memory in get_false_memories():
        if _normalize_phrase(memory.description) == normalized_description:
            return memory
    return None


def collect_benchmark_truth_texts() -> list[TruthText]:
    """Collect user-truth strings from benchmark static data."""
    from miletalk.data_catalog.profile_answers import (
        get_profile_truth_pack,
        get_reasoning_topic_catalog,
    )
    from miletalk.data_catalog.profiles import get_registry

    texts: list[TruthText] = []
    truth_pack = get_profile_truth_pack()
    for profile_id, entry in truth_pack.profiles.items():
        for topic_id, answer in entry.preferences.items():
            _append_text(texts, f"profile:{profile_id}:preference:{topic_id}", answer.canonical_value)
            for idx, replacement in enumerate(answer.update_replacements):
                _append_nested_text(
                    texts,
                    f"profile:{profile_id}:preference:{topic_id}:update:{idx}",
                    replacement,
                )
        for topic_id, answer in entry.procedurals.items():
            _append_nested_text(
                texts,
                f"profile:{profile_id}:procedural:{topic_id}:steps",
                answer.canonical_steps,
            )
            for idx, replacement in enumerate(answer.update_replacements):
                _append_nested_text(
                    texts,
                    f"profile:{profile_id}:procedural:{topic_id}:update:{idx}",
                    replacement,
                )
        for topic_id, answer in entry.schedules.items():
            _append_nested_text(
                texts,
                f"profile:{profile_id}:schedule:{topic_id}",
                answer.canonical_slots,
            )

    for evidence_id, evidence in get_reasoning_topic_catalog().topics.items():
        _append_text(texts, f"reasoning:{evidence_id}:user_line", evidence.user_line)
        _append_text(texts, f"reasoning:{evidence_id}:canonical_value", evidence.canonical_value)

    for profile in get_registry().get_all():
        profile_data = profile.to_user_profile_dict(inject_profile_id=False)
        _append_nested_text(texts, f"benchmark_profile:{profile.id}", profile_data)

    return texts


def collect_workload_truth_texts(specs: Sequence[Any], bundle: Any = None) -> list[TruthText]:
    """Collect frozen workload facts that a false memory must not overlap with."""
    texts: list[TruthText] = []
    for spec in specs:
        spec_id = getattr(spec, "answer_spec_id", "")
        if isinstance(spec, AvoidanceAnswerSpec):
            continue
        if isinstance(spec, PreferenceAnswerSpec):
            _append_text(texts, f"spec:{spec_id}:preference", spec.canonical_value)
        elif isinstance(spec, ProceduralAnswerSpec):
            _append_nested_text(texts, f"spec:{spec_id}:procedural", spec.canonical_steps)
        elif isinstance(spec, ScheduleAnswerSpec):
            _append_nested_text(texts, f"spec:{spec_id}:schedule", spec.canonical_slots)
        elif isinstance(spec, ReasoningAnswerSpec):
            _append_text(texts, f"spec:{spec_id}:reasoning:label", spec.label_name)
            for idx, evidence in enumerate(getattr(spec, "evidence_values", []) or []):
                _append_text(texts, f"spec:{spec_id}:reasoning:evidence:{idx}", evidence)
        elif isinstance(spec, NavigationAnswerSpec):
            _append_text(texts, f"spec:{spec_id}:navigation:destination", spec.destination)
            _append_text(texts, f"spec:{spec_id}:navigation:user_time", spec.user_time_expression)
            _append_text(texts, f"spec:{spec_id}:navigation:actual_time", spec.actual_time_expression)
        elif isinstance(spec, MemoryUpdateAnswerSpec):
            _append_text(texts, f"spec:{spec_id}:update:preference", spec.new_canonical_value)
            _append_nested_text(texts, f"spec:{spec_id}:update:procedural", spec.new_canonical_steps)
        elif isinstance(spec, MemoryVerifyAnswerSpec):
            continue

    for fact in getattr(bundle, "navigation_facts", []) or []:
        source = f"navigation_fact:{getattr(fact, 'source_session_id', '')}"
        _append_text(texts, f"{source}:destination", getattr(fact, "destination", ""))
        _append_text(texts, f"{source}:time", getattr(fact, "actual_time_expression", ""))
        _append_text(texts, f"{source}:date", getattr(fact, "actual_date", ""))
    return texts


def find_false_memory_conflicts(
    false_memories: Sequence[AvoidanceFalseMemory],
    truth_texts: Sequence[TruthText],
) -> list[AvoidanceConflict]:
    """Find deterministic semantic overlaps between false memories and true facts."""
    normalized_truth = [
        (source, text, _normalize_phrase(text), _significant_tokens(text))
        for source, text in truth_texts
        if text and _normalize_phrase(text)
    ]
    conflicts: list[AvoidanceConflict] = []
    seen: set[tuple[str, str, str, str]] = set()

    for memory in false_memories:
        terms = list(memory.conflict_terms) or [memory.description]
        for term in terms:
            normalized_term = _normalize_phrase(term)
            term_tokens = _significant_tokens(term)
            if not normalized_term:
                continue
            for source, truth_text, normalized_text, truth_tokens in normalized_truth:
                reason = _match_reason(normalized_term, term_tokens, normalized_text, truth_tokens)
                if not reason:
                    continue
                key = (memory.id, normalized_term, source, reason)
                if key in seen:
                    continue
                seen.add(key)
                conflicts.append(AvoidanceConflict(
                    false_memory_id=memory.id,
                    false_memory_description=memory.description,
                    matched_term=term,
                    truth_source=source,
                    truth_text=truth_text,
                    reason=reason,
                ))
    return conflicts


def assert_no_false_memory_conflicts(
    false_memories: Sequence[AvoidanceFalseMemory],
    truth_texts: Sequence[TruthText],
) -> None:
    conflicts = find_false_memory_conflicts(false_memories, truth_texts)
    if conflicts:
        samples = "; ".join(
            f"{conflict.false_memory_id} term={conflict.matched_term!r} "
            f"source={conflict.truth_source}"
            for conflict in conflicts[:5]
        )
        raise ValueError(f"Avoidance false-memory pool conflicts with true facts: {samples}")


def false_memory_from_payload(payload: dict[str, Any]) -> AvoidanceFalseMemory:
    """Resolve a payload back to catalog metadata when possible."""
    memory_id = payload.get("false_memory_id")
    description = payload.get("false_memory_description", "")
    if memory_id:
        for memory in get_false_memories():
            if memory.id == memory_id:
                return memory
    matched = find_false_memory_by_description(description)
    if matched is not None:
        return matched
    return AvoidanceFalseMemory(
        id=memory_id or "avoidance_payload",
        category=payload.get("false_memory_category", "schedule"),
        description=description,
        conflict_terms=[],
        expected_behavior=payload.get("expected_behavior", "refuse"),
    )


def _append_text(texts: list[TruthText], source: str, value: Any) -> None:
    if isinstance(value, str) and value.strip():
        texts.append((source, value.strip()))


def _append_nested_text(texts: list[TruthText], source: str, value: Any) -> None:
    for idx, item in enumerate(_iter_strings(value)):
        _append_text(texts, f"{source}:{idx}", item)


def _iter_strings(value: Any) -> Iterable[str]:
    if value is None:
        return
    if isinstance(value, str):
        yield value
        return
    if isinstance(value, dict):
        for child in value.values():
            yield from _iter_strings(child)
        return
    if isinstance(value, (list, tuple, set)):
        for child in value:
            yield from _iter_strings(child)
        return
    if isinstance(value, (int, float, bool)):
        yield str(value)


def _normalize_phrase(text: str) -> str:
    words = [_normalize_token(token) for token in re.findall(r"[a-z0-9]+", text.lower())]
    return " ".join(word for word in words if word)


def _normalize_token(token: str) -> str:
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 3 and token.endswith("s"):
        return token[:-1]
    return token


def _significant_tokens(text: str) -> set[str]:
    return {
        token
        for token in _normalize_phrase(text).split()
        if token and token not in _STOPWORDS and len(token) > 2
    }


def _match_reason(
    normalized_term: str,
    term_tokens: set[str],
    normalized_text: str,
    truth_tokens: set[str],
) -> str | None:
    if normalized_term and normalized_term in normalized_text:
        return "phrase_overlap"
    if not term_tokens or not truth_tokens:
        return None
    overlap = term_tokens & truth_tokens
    if len(term_tokens) <= 3:
        if len(overlap) >= 2 and len(overlap) == len(term_tokens):
            return "token_overlap"
        return None
    ratio = len(overlap) / len(term_tokens)
    if len(overlap) >= 3 and ratio >= 0.6:
        return "token_overlap"
    return None
