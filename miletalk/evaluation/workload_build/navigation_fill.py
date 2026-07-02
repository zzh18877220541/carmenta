"""Build-time navigation recall fill helpers."""
from __future__ import annotations

import random
from datetime import datetime
from typing import List, Optional

from miletalk.core.models import NavigationSchedule, Script
from miletalk.evaluation.workload import NavigationFact
from miletalk.evaluation.workload_build.scheduler import navigation_time_expression_for_link


def _navigation_reference_date(schedule: NavigationSchedule) -> Optional[datetime]:
    context = getattr(schedule, "template_context", None) or {}
    calendar_date = context.get("calendar_date")
    if calendar_date:
        try:
            return datetime.strptime(calendar_date, "%Y-%m-%d")
        except (TypeError, ValueError):
            pass
    if schedule.start_time:
        return schedule.start_time.replace(tzinfo=None)
    return None


def _parse_navigation_fact_timestamp(fact: NavigationFact) -> Optional[datetime]:
    try:
        timestamp = datetime.fromisoformat(str(fact.timestamp))
    except (TypeError, ValueError):
        return None
    return timestamp.replace(tzinfo=None)


def _navigation_fact_session_id(fact: NavigationFact) -> int:
    try:
        return int((fact.metadata or {}).get("session_id", 0))
    except (TypeError, ValueError):
        return 0


def _candidate_navigation_facts(
    session_id: int,
    schedule: NavigationSchedule,
    nav_facts: List[NavigationFact],
) -> list[tuple[NavigationFact, datetime, int]]:
    reference_date = _navigation_reference_date(schedule)
    candidates: list[tuple[NavigationFact, datetime, int]] = []
    for fact in nav_facts:
        fact_session = _navigation_fact_session_id(fact)
        if fact_session and fact_session >= session_id:
            continue
        timestamp = _parse_navigation_fact_timestamp(fact)
        if timestamp is None:
            continue
        if reference_date is None:
            gap_days = max(1, int(getattr(schedule, "pre_link_number", 1) or 1))
        else:
            gap_days = (reference_date.date() - timestamp.date()).days
        if 1 <= gap_days <= 7:
            candidates.append((fact, timestamp, gap_days))
    return candidates


def _fill_single_navigation_schedule(
    session_id: int,
    schedule: NavigationSchedule,
    nav_facts: List[NavigationFact],
    rng: random.Random,
    used_destinations: Optional[set[str]] = None,
) -> None:
    candidates = _candidate_navigation_facts(session_id, schedule, nav_facts)
    if not candidates:
        return
    if used_destinations:
        unused_candidates = [
            candidate
            for candidate in candidates
            if candidate[0].destination.strip().lower() not in used_destinations
        ]
        if unused_candidates:
            candidates = unused_candidates

    preferred_gap = int(getattr(schedule, "pre_link_number", 0) or 0)
    exact_gap_candidates = [
        candidate for candidate in candidates if candidate[2] == preferred_gap
    ]

    if schedule.correct:
        fact, timestamp, actual_gap = rng.choice(exact_gap_candidates or candidates)
        user_gap = actual_gap
    else:
        fact, timestamp, actual_gap = rng.choice(candidates)
        max_gap = max(gap for _, _, gap in candidates)
        allowed_gaps = [
            gap for gap in range(1, min(7, max_gap) + 1) if gap != actual_gap
        ]
        if preferred_gap in allowed_gaps:
            user_gap = preferred_gap
        elif allowed_gaps:
            user_gap = allowed_gaps[0]
        else:
            schedule.correct = True
            user_gap = actual_gap

    schedule.destination = fact.destination
    schedule.actual_date = timestamp
    schedule.actual_time_expression = navigation_time_expression_for_link(actual_gap)
    schedule.pre_link_number = user_gap
    schedule.user_time_expression = navigation_time_expression_for_link(user_gap)
    schedule.is_ready = True
    if used_destinations is not None:
        used_destinations.add(schedule.destination.strip().lower())


def fill_navigation_schedules_from_facts(
    navigation_sessions: list[tuple[int, NavigationSchedule]],
    nav_facts: List[NavigationFact],
    *,
    seed: Optional[int] = None,
) -> None:
    """Fill NavigationSchedule objects from already materialized canonical facts."""
    rng = random.Random(seed)
    used_destinations: set[str] = set()
    for session_id, schedule in navigation_sessions:
        _fill_single_navigation_schedule(
            session_id,
            schedule,
            nav_facts,
            rng,
            used_destinations=used_destinations,
        )
        if not getattr(schedule, "is_ready", False):
            raise ValueError(
                "Navigation recall schedule could not be filled from prior "
                f"canonical navigation facts (session_id={session_id})."
            )


def extract_nav_fact_to_value(
    script: Script,
    session_id: int,
) -> Optional[NavigationFact]:
    """Return canonical navigation fact from a script if applicable, else None."""
    from miletalk.evaluation.runtime.helpers import _extract_canonical_nav_fact

    record = _extract_canonical_nav_fact(script, session_id)
    if record is None:
        return None
    ts = record.timestamp.replace(tzinfo=None) if record.timestamp.tzinfo else record.timestamp
    return NavigationFact(
        destination=record.destination,
        timestamp=ts.isoformat(),
        metadata=record.metadata,
    )
