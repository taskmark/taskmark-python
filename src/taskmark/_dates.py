"""Date utilities using Pendulum."""

from __future__ import annotations

from typing import cast

import pendulum
from pendulum import Date, DateTime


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
