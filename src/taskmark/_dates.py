"""Date utilities using Pendulum."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, cast

import pendulum
from pendulum import Date, DateTime

if TYPE_CHECKING:
    from taskmark._types import Frontmatter

# Regex to detect if a date string has an explicit timezone offset
_TZ_OFFSET_PATTERN = re.compile(r"[+-]\d{2}:\d{2}$")


def today(tz: str | None = None) -> str:
    """Get today's date as ISO string.

    Args:
        tz: Optional timezone (for future use)

    Returns:
        ISO date string (YYYY-MM-DD)
    """
    if tz is None:
        return pendulum.today().to_date_string()
    return pendulum.today(tz).to_date_string()


def parse_date(date_str: str) -> Date:
    """Parse ISO date string to Pendulum Date."""
    parsed = pendulum.parse(date_str)
    # pendulum.parse returns DateTime for date strings
    return cast(DateTime, parsed).date()


def to_iso(d: Date) -> str:
    """Convert Pendulum Date to ISO string."""
    return d.to_date_string()


def has_explicit_timezone(date_str: str) -> bool:
    """Check if a date string has an explicit timezone offset like +01:00 or -05:00."""
    return bool(_TZ_OFFSET_PATTERN.search(date_str))


def has_time_component(date_str: str) -> bool:
    """Check if a date string has a time component (contains 'T')."""
    return "T" in date_str


def format_date(
    date_str: str,
    frontmatter: Frontmatter | None,
    *,
    original_date_str: str | None = None,
) -> str:
    """Format a date string according to frontmatter settings.

    Args:
        date_str: ISO date string to format
        frontmatter: Frontmatter with datetime_format and timezone settings
        original_date_str: Original date string (to preserve explicit timezone)

    Returns:
        Formatted date string

    Rules:
        1. If no frontmatter or no datetime_format, return ISO 8601 format
        2. If datetime_format contains bracket syntax [ ], remove bracketed portions for date-only
        3. If original had explicit timezone offset, preserve it (don't convert)
        4. If original had time but no timezone, apply frontmatter timezone
        5. If locale is set, use pendulum.format() for localized month/day names
    """
    # Check if we have any formatting to apply
    if frontmatter is None or frontmatter.datetime_format is None:
        return date_str

    # Check if original had explicit timezone or time component
    check_str = original_date_str or date_str
    explicit_tz = has_explicit_timezone(check_str)
    has_time = has_time_component(check_str)

    try:
        # Parse the date
        parsed = pendulum.parse(date_str)
        if parsed is None:
            return date_str

        dt = cast(DateTime, parsed)

        # Apply bracket syntax: [ %H:%M] is optional time portion
        fmt = _apply_bracket_syntax(frontmatter.datetime_format, has_time)

        # Date-only inputs: use format with brackets stripped
        if not has_time:
            return _format_with_locale(dt, fmt, frontmatter.locale).strip()

        # Has time - set timezone (not convert) if no explicit offset
        # The date is assumed to already be in the frontmatter timezone
        if not explicit_tz and frontmatter.timezone:
            try:
                # Use set() to assign timezone without converting time
                # This treats the time as already being in that timezone
                tz = pendulum.timezone(frontmatter.timezone)
                dt = dt.set(tz=tz)
            except Exception:
                pass  # Invalid timezone, use as-is

        return _format_with_locale(dt, fmt, frontmatter.locale)

    except Exception:
        # Parsing failed - return as-is
        return date_str


def _apply_bracket_syntax(fmt: str, has_time: bool) -> str:
    """Apply bracket syntax for optional time portions.

    Format: %d/%m/%Y[ %H:%M]
    - If has_time: remove brackets, keep content → %d/%m/%Y %H:%M
    - If date-only: remove brackets and content → %d/%m/%Y
    """
    import re

    if has_time:
        # Remove brackets, keep content
        return re.sub(r"\[([^\]]+)\]", r"\1", fmt)
    else:
        # Remove brackets and content
        return re.sub(r"\[[^\]]+\]", "", fmt)


def _format_with_locale(dt: DateTime, fmt: str, locale: str | None) -> str:
    """Format a datetime using the given format and optional locale.

    If locale is set, converts strftime format to pendulum format for localization.
    """
    if locale is None:
        # No locale - use strftime directly
        return dt.strftime(fmt)

    # Convert strftime format to pendulum format for locale support
    pendulum_fmt = _strftime_to_pendulum(fmt)
    try:
        return dt.format(pendulum_fmt, locale=locale)
    except Exception:
        # Fallback to strftime if locale fails
        return dt.strftime(fmt)


def _strftime_to_pendulum(fmt: str) -> str:
    """Convert strftime format codes to pendulum format tokens.

    Pendulum uses different tokens than strftime:
    - %Y -> YYYY (4-digit year)
    - %m -> MM (2-digit month)
    - %d -> DD (2-digit day)
    - %H -> HH (24-hour)
    - %M -> mm (minute)
    - %S -> ss (second)
    - %B -> MMMM (full month name)
    - %b -> MMM (abbreviated month name)
    - %A -> dddd (full weekday name)
    - %a -> ddd (abbreviated weekday name)
    - %z -> ZZ (timezone offset)
    - %Z -> z (timezone name)
    - %p -> A (AM/PM)
    - %I -> hh (12-hour)

    Literal text (not format codes) must be escaped in square brackets.
    """
    import re

    # First, find all strftime codes and their positions
    strftime_pattern = re.compile(r"%[YmdHMSBbAazZpI]")

    # Split by format codes, keeping the delimiters
    parts = strftime_pattern.split(fmt)
    codes = strftime_pattern.findall(fmt)

    # Map strftime codes to pendulum tokens
    code_map = {
        "%Y": "YYYY",
        "%m": "MM",
        "%d": "DD",
        "%H": "HH",
        "%M": "mm",
        "%S": "ss",
        "%B": "MMMM",
        "%b": "MMM",
        "%A": "dddd",
        "%a": "ddd",
        "%z": "ZZ",
        "%Z": "z",
        "%p": "A",
        "%I": "hh",
    }

    # Build result by interleaving escaped literals with converted codes
    result = []
    for i, part in enumerate(parts):
        # Escape literal text in square brackets if it contains letters
        if part and re.search(r"[a-zA-Z]", part):
            result.append(f"[{part}]")
        elif part:
            result.append(part)

        # Add the converted code (if there is one)
        if i < len(codes):
            result.append(code_map.get(codes[i], codes[i]))

    return "".join(result)


