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
        frontmatter: Frontmatter with date_format, datetime_format, and timezone settings
        original_date_str: Original date string (to preserve explicit timezone)

    Returns:
        Formatted date string

    Rules:
        1. If no frontmatter or no format settings, return ISO 8601 format
        2. If original was date-only (no time), use date_format
        3. If original had time component, use datetime_format (or date_format + ISO time)
        4. If original had explicit timezone offset, preserve it (don't convert)
        5. If original had time but no timezone, apply frontmatter timezone
        6. If locale is set, use pendulum.format() for localized month/day names
    """
    # Check if we have any formatting to apply
    if frontmatter is None:
        return date_str

    has_date_fmt = frontmatter.date_format is not None
    has_datetime_fmt = frontmatter.datetime_format is not None

    if not has_date_fmt and not has_datetime_fmt:
        # No formatting - return as-is (ISO 8601)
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

        # Date-only inputs: use date_format
        if not has_time:
            if has_date_fmt:
                return _format_with_locale(
                    dt, frontmatter.date_format, frontmatter.locale  # type: ignore[arg-type]
                ).strip()
            # No date_format but has datetime_format - strip time portion
            if has_datetime_fmt:
                date_only_format = _strip_time_format(frontmatter.datetime_format)  # type: ignore[arg-type]
                return _format_with_locale(dt, date_only_format, frontmatter.locale).strip()
            return date_str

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

        # Has time - prefer datetime_format if available
        if has_datetime_fmt:
            return _format_with_locale(
                dt, frontmatter.datetime_format, frontmatter.locale  # type: ignore[arg-type]
            )

        # No datetime_format - use date_format
        if has_date_fmt:
            # Check if date_format already includes time formatting
            if _has_time_format(frontmatter.date_format):  # type: ignore[arg-type]
                # date_format has time codes, use it directly
                return _format_with_locale(
                    dt, frontmatter.date_format, frontmatter.locale  # type: ignore[arg-type]
                )
            else:
                # date_format is date-only, append ISO time
                date_part = _format_with_locale(
                    dt, frontmatter.date_format, frontmatter.locale  # type: ignore[arg-type]
                )
                time_part = dt.strftime("T%H:%M")
                return f"{date_part}{time_part}"

        return date_str

    except Exception:
        # Parsing failed - return as-is
        return date_str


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


def _has_time_format(fmt: str) -> bool:
    """Check if a strftime format string has time-related format codes."""
    import re

    # Time format codes: %H, %M, %S, %I, %p (12-hour), %f (microseconds)
    # Timezone codes: %z, %Z
    time_codes = re.compile(r"%[HMSIfpzZ]")
    return bool(time_codes.search(fmt))


def _strip_time_format(fmt: str) -> str:
    """Remove time-related format codes from a strftime format string.

    Removes: %H, %M, %S, %f, %z, %Z, %I, %p and any surrounding separators.
    """
    import re

    # Remove time format codes and their common separators
    # This handles patterns like "%Y-%m-%d %H:%M %z" -> "%Y-%m-%d"
    time_codes = r"[:\s]*%[HMSfzZIp]"
    result = re.sub(time_codes, "", fmt)
    # Clean up any trailing/leading whitespace or separators
    result = result.strip().rstrip("T :").strip()
    return result if result else "%Y-%m-%d"  # Fallback to ISO date
