"""
Time conversion utilities.

Parses English relative-time expressions (e.g. "next Friday", "Thursday",
"the day after tomorrow", "in 3 days") into concrete dates, and formats
concrete dates back into English relative-weekday expressions.

Week boundary semantics (kept identical to the original Chinese version):
- Weekdays are Monday-indexed: Monday=0 ... Sunday=6 (Python ``date.weekday()``).
- "this {weekday}" resolves to that weekday within the current Monday–Sunday
  week, which may be in the past (e.g. on a Friday, "this Monday" is 4 days ago).
- "next {weekday}" / "last {weekday}" shift that target by exactly +7 / -7 days.
  So on a Sunday, "next Monday" is tomorrow; on a Monday, "last Monday" is 7
  days ago.
- The reverse formatter (:func:`format_relative_weekday`) uses a Sunday-end
  window: a future date is "this"/"next"/"the {weekday} after next" depending on
  how many Sunday boundaries lie between the reference date and the target.
"""

import re
from datetime import datetime, timedelta
from typing import Optional, Tuple, List

# English weekday names indexed Monday=0 ... Sunday=6.
WEEKDAY_NAME = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
]

# Lowercased weekday tokens (full names + common 3-letter abbreviations) -> index.
WEEKDAY_MAP = {
    "monday": 0, "mon": 0,
    "tuesday": 1, "tue": 1, "tues": 1,
    "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3, "thur": 3, "thurs": 3,
    "friday": 4, "fri": 4,
    "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
}

# Weekday alternation for use inside regular expressions (longest first so that
# e.g. "thurs" is preferred over "thu").
_WEEKDAY_ALT = "|".join(sorted(WEEKDAY_MAP.keys(), key=len, reverse=True))

# Month names for date formatting, indexed by month number (1-based).
_MONTH_NAME = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def get_weekday_name(date: datetime) -> str:
    """Return the English weekday name for a date (e.g. "Friday")."""
    return WEEKDAY_NAME[date.weekday()]


def parse_relative_weekday(text: str, reference_date: datetime) -> Optional[Tuple[datetime, str]]:
    """
    Parse an English relative-time expression into a concrete date.

    Supported forms (case-insensitive):
    - today / tomorrow / the day after tomorrow
    - yesterday / the day before yesterday
    - {weekday} / this {weekday}        -> within the current Mon-Sun week
    - next {weekday}                    -> this {weekday} shifted by +7 days
    - last {weekday}                    -> this {weekday} shifted by -7 days

    where {weekday} is a full name or 3-letter abbreviation (Monday/Mon, ...).

    Args:
        text: text containing a relative-time expression.
        reference_date: the reference date ("today").

    Returns:
        ``(target_date, matched_text)`` or ``None`` if nothing matched.
    """
    lowered = text.lower()

    # Special day words, ordered so that longer phrases match before their
    # substrings ("the day after tomorrow" before "tomorrow").
    special_days = [
        ("the day after tomorrow", 2),
        ("day after tomorrow", 2),
        ("the day before yesterday", -2),
        ("day before yesterday", -2),
        ("tomorrow", 1),
        ("yesterday", -1),
        ("today", 0),
    ]

    for word, delta in special_days:
        idx = lowered.find(word)
        if idx != -1:
            target_date = reference_date + timedelta(days=delta)
            # Preserve original casing of the matched span.
            return target_date, text[idx:idx + len(word)]

    # Relative weekday patterns. ``week_offset``: 0=this, 1=next, -1=last.
    patterns = [
        (rf"\bnext\s+({_WEEKDAY_ALT})\b", 1),
        (rf"\blast\s+({_WEEKDAY_ALT})\b", -1),
        (rf"\bthis\s+({_WEEKDAY_ALT})\b", 0),
        (rf"\b({_WEEKDAY_ALT})\b", 0),
    ]

    for pattern, week_offset in patterns:
        match = re.search(pattern, lowered)
        if match:
            target_weekday = WEEKDAY_MAP.get(match.group(1))
            if target_weekday is not None:
                target_date = calculate_target_date(
                    reference_date, target_weekday, week_offset
                )
                # Return the matched span from the original-cased text.
                return target_date, text[match.start():match.end()]

    return None


def parse_days_offset(text: str, reference_date: datetime) -> Optional[datetime]:
    """
    Parse "N days ago" / "in N days" / "N days later" style offsets.

    Case-insensitive. Returns the resolved date or ``None`` if no such pattern
    is present.

    Args:
        text: text containing the offset expression.
        reference_date: the reference date ("today").

    Returns:
        the resolved date, or ``None``.
    """
    lowered = text.lower()

    match_ago = re.search(r"(\d+)\s*days?\s+ago", lowered)
    if match_ago:
        return reference_date - timedelta(days=int(match_ago.group(1)))

    # "in N days" or "N days later" / "N days from now".
    match_later = re.search(r"in\s+(\d+)\s*days?\b", lowered)
    if match_later:
        return reference_date + timedelta(days=int(match_later.group(1)))

    match_later2 = re.search(r"(\d+)\s*days?\s+(?:later|from now)", lowered)
    if match_later2:
        return reference_date + timedelta(days=int(match_later2.group(1)))

    return None


def calculate_target_date(reference_date: datetime, target_weekday: int, week_offset: int) -> datetime:
    """
    Compute a concrete date from a target weekday and a week offset.

    Args:
        reference_date: the reference date.
        target_weekday: target weekday (0=Monday ... 6=Sunday).
        week_offset: week shift (0=this week, 1=next, -1=last, 2=week after next).

    Returns:
        the resolved date.
    """
    current_weekday = reference_date.weekday()
    days_diff = target_weekday - current_weekday
    days_diff += week_offset * 7
    return reference_date + timedelta(days=days_diff)


def extract_and_replace_relative_dates(text: str, reference_date: datetime) -> Tuple[str, List[dict]]:
    """
    Find every relative-date expression in ``text`` and replace it with a
    concrete formatted date.

    Args:
        text: source text.
        reference_date: the reference date.

    Returns:
        ``(replaced_text, replacement_records)``.

    Example:
        >>> text = "Pick someone up at the airport at 3pm next Friday"
        >>> reference_date = datetime(2026, 6, 10)  # a Wednesday
        >>> new_text, records = extract_and_replace_relative_dates(text, reference_date)
        >>> print(new_text)
        "Pick someone up at the airport at 3pm June 19, 2026 (Friday)"
    """
    replacements: List[dict] = []
    result_text = text

    # Special day words (longest first to avoid partial matches).
    special_days = [
        ("the day after tomorrow", 2),
        ("day after tomorrow", 2),
        ("the day before yesterday", -2),
        ("day before yesterday", -2),
        ("tomorrow", 1),
        ("yesterday", -1),
        ("today", 0),
    ]

    for word, delta in special_days:
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        match = pattern.search(result_text)
        if match:
            target_date = reference_date + timedelta(days=delta)
            formatted = format_date_with_weekday(target_date)
            result_text = result_text[:match.start()] + formatted + result_text[match.end():]
            replacements.append({
                "original": match.group(0),
                "replaced": formatted,
                "date": target_date.strftime("%Y-%m-%d"),
            })

    # Relative weekday patterns (longer qualifiers first). A negative lookbehind
    # for "(" avoids re-replacing the weekday inside an already-formatted date
    # such as "June 19, 2026 (Friday)".
    patterns = [
        (rf"\bnext\s+({_WEEKDAY_ALT})\b", 1),
        (rf"\blast\s+({_WEEKDAY_ALT})\b", -1),
        (rf"\bthis\s+({_WEEKDAY_ALT})\b", 0),
        (rf"(?<!\()\b({_WEEKDAY_ALT})\b", 0),
    ]

    for pattern, week_offset in patterns:
        regex = re.compile(pattern, re.IGNORECASE)
        while True:
            match = regex.search(result_text)
            if not match:
                break

            target_weekday = WEEKDAY_MAP.get(match.group(1).lower())
            if target_weekday is None:
                break

            target_date = calculate_target_date(
                reference_date, target_weekday, week_offset
            )
            formatted = format_date_with_weekday(target_date)
            original = match.group(0)
            result_text = result_text[:match.start()] + formatted + result_text[match.end():]
            replacements.append({
                "original": original,
                "replaced": formatted,
                "date": target_date.strftime("%Y-%m-%d"),
            })

    return result_text, replacements


def format_date_with_weekday(date: datetime) -> str:
    """Format a date with its weekday, e.g. "June 14, 2026 (Saturday)"."""
    weekday_name = get_weekday_name(date)
    return f"{_MONTH_NAME[date.month]} {date.day}, {date.year} ({weekday_name})"


def format_date_short(date: datetime) -> str:
    """Format a date in short form, e.g. "June 14"."""
    return f"{_MONTH_NAME[date.month]} {date.day}"


def format_relative_weekday(target_date: datetime, reference_date: datetime) -> str:
    """
    Format a target date as an English relative expression versus a reference.

    The window boundary is Sunday-end (mirrors the original implementation):
    "this week" spans from the reference date through the coming Sunday.

    Args:
        target_date: the target date.
        reference_date: the reference date ("today").

    Returns:
        An expression such as "Friday", "next Monday", or "the Wednesday after next".

    Example:
        >>> reference = datetime(2026, 6, 10)  # Wednesday
        >>> format_relative_weekday(datetime(2026, 6, 12), reference)
        'Friday'
        >>> format_relative_weekday(datetime(2026, 6, 15), reference)
        'next Monday'
    """
    target_weekday = target_date.weekday()
    reference_weekday = reference_date.weekday()
    weekday_name = WEEKDAY_NAME[target_weekday]

    days_diff = (target_date.date() - reference_date.date()).days
    days_to_sunday = 6 - reference_weekday  # days until the coming Sunday

    if days_diff < 0:
        # Past dates.
        if days_diff >= -7:
            return f"last {weekday_name}"
        weeks_ago = (-days_diff - 1) // 7 + 1
        if weeks_ago == 1:
            return f"last {weekday_name}"
        return f"{weekday_name} {weeks_ago} weeks ago"
    elif days_diff == 0:
        return "today"
    elif days_diff == 1:
        return "tomorrow"
    elif days_diff == 2:
        return "the day after tomorrow"
    elif days_diff <= days_to_sunday:
        # Within the current (Mon-Sun) week.
        return f"this {weekday_name}"
    elif days_diff <= days_to_sunday + 7:
        # Next week.
        return f"next {weekday_name}"
    elif days_diff <= days_to_sunday + 14:
        # The week after next.
        return f"the {weekday_name} after next"
    else:
        # Further into the future.
        weeks_later = (days_diff - days_to_sunday - 1) // 7 + 1
        return f"{weekday_name} in {weeks_later} weeks"


def format_datetime_with_relative_weekday(target_date: datetime, reference_date: datetime) -> str:
    """
    Format a datetime with a relative-weekday suffix.

    Args:
        target_date: the target datetime.
        reference_date: the reference date ("today").

    Returns:
        e.g. "2026-06-12 15:00:00 (Friday)" or "2026-06-15 09:30:00 (next Monday)".
    """
    relative_weekday = format_relative_weekday(target_date, reference_date)
    return f"{target_date.strftime('%Y-%m-%d %H:%M:%S')} ({relative_weekday})"


# ============================================================
# Convenience functions
# ============================================================

def normalize_memory_time(content: str, reference_date: datetime) -> Tuple[str, bool, List[dict]]:
    """
    Normalize relative-time expressions inside memory content.

    Args:
        content: the memory content.
        reference_date: the reference date ("today").

    Returns:
        ``(normalized_content, was_modified, replacement_records)``.

    Example:
        >>> content = "Pick up mom at the airport at 3pm next Friday, flight MU5137"
        >>> reference_date = datetime(2026, 6, 10)
        >>> new_content, modified, records = normalize_memory_time(content, reference_date)
        >>> print(new_content)
        "Pick up mom at the airport at 3pm June 19, 2026 (Friday), flight MU5137"
    """
    new_content, replacements = extract_and_replace_relative_dates(content, reference_date)
    modified = len(replacements) > 0
    return new_content, modified, replacements
