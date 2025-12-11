"""Transform Lark parse tree to Task dicts."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, ClassVar

from lark import Token, Transformer, Tree, v_args

from taskmark._types import (
    CHECKBOX_TO_STATE,
    ParsedHeading,
    ParsedNote,
    ParsedTask,
    TaskState,
)


def _is_valid_date(date_str: str) -> bool:
    """Check if a date string is a valid date.

    Supports YYYY-MM-DD and YYYY-MM-DDTHH:MM:SS formats.
    Returns False for invalid dates like 2025-02-30 or 2025-13-01.
    """
    # Extract just the date part (before T if present)
    date_part = date_str.split("T")[0] if "T" in date_str else date_str

    try:
        # Parse as date to validate
        datetime.strptime(date_part, "%Y-%m-%d")
        return True
    except ValueError:
        return False


class TaskmarkTransformer(Transformer[Token, Any]):
    """Transform Lark parse tree into ParsedTask and ParsedHeading objects."""

    # Duration pattern: ~2h, ~30m, ~90min, ~1d, ~1.5h, ~.5h (decimals allowed)
    _DURATION_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"~(\d*\.?\d+)(min|[hmd])")

    def __init__(self, minutes_per_day: int = 480) -> None:
        """Initialize transformer with config."""
        super().__init__()
        self._minutes_per_day = minutes_per_day

    def _get_duration_multipliers(self) -> dict[str, int]:
        """Get duration multipliers.

        Note: 'd' uses 24-hour days (1440 min) per spec, not work days.
        """
        return {"h": 60, "m": 1, "min": 1, "d": 1440}

    @v_args(inline=True)
    def checkbox(self, token: Token) -> TaskState:
        """Convert checkbox token to TaskState."""
        return CHECKBOX_TO_STATE[token.value]

    def content_item(self, items: list[Token]) -> tuple[str, str | int] | tuple[str, str, str]:
        """Process a content item (word or metadata token)."""
        token = items[0]
        value = token.value

        if token.type == "PROJECT":
            return ("project", value[1:])  # Strip +
        elif token.type == "TAG":
            return ("tag", value[1:])  # Strip #
        elif token.type == "ASSIGNEE":
            return ("assignee", value[1:])  # Strip @
        elif token.type == "PRIORITY":
            return ("priority", value[1:-1])  # Strip ()
        elif token.type == "DURATION":
            match = self._DURATION_PATTERN.match(value)
            if match:
                num = float(match.group(1))
                unit = match.group(2)
                multipliers = self._get_duration_multipliers()
                # Return raw string (without ~) and computed minutes
                raw_estimate = value[1:]  # Strip ~ prefix
                return ("duration", raw_estimate, int(num * multipliers[unit]))
            return ("duration", value[1:], 0)  # Still capture raw string
        elif token.type == "KEYVALUE_QUOTED":
            # Handle quoted values: key:"value with spaces"
            key, _, rest = value.partition(":")
            # Strip surrounding quotes from value
            val = rest[1:-1] if rest.startswith('"') and rest.endswith('"') else rest
            # Unescape escaped quotes and backslashes: \" -> ", \\ -> \
            val = val.replace('\\"', '"').replace("\\\\", "\\")
            return ("keyvalue", key, val)
        elif token.type in ("KEYVALUE", "KEYVALUE_GREEDY"):
            key, _, val = value.partition(":")
            # Handle angle-bracket URLs: url:<https://example.com> -> url:https://example.com
            if val.startswith("<") and val.endswith(">"):
                val = val[1:-1]
            # Detect malformed fields (multiple colons that aren't URLs or ISO datetimes)
            # ISO datetime format: 2024-03-15T09:00 or 2024-03-15T09:00:30
            if ":" in val and not val.startswith(("http://", "https://", "//")):
                # Check if it looks like an ISO datetime (contains T followed by time)
                if "T" not in val or not re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", val):
                    return ("malformed_keyvalue", key, val)
            return ("keyvalue", key, val)
        elif token.type == "ESCAPED":
            # Escaped markers: john\@example.com -> john@example.com
            # Remove backslashes before @, #, +, ~, :
            # Handle \\ -> \ (double backslash to single)
            cleaned = re.sub(r"\\\\", "\x00", value)  # Temporarily replace \\
            cleaned = re.sub(r"\\([@#+~:])", r"\1", cleaned)  # Remove \ before markers
            cleaned = cleaned.replace("\x00", "\\")  # Restore single backslash
            return ("word", cleaned)
        elif token.type == "WORD_COLON":
            # Words ending with colon that aren't key:value (e.g., "chars:")
            return ("word", value)
        else:
            # WORD - regular text
            return ("word", value)

    @v_args(tree=True)
    def task(self, tree: Tree[Token]) -> ParsedTask:
        """Build ParsedTask from parsed components."""
        state: TaskState = TaskState.OPEN
        title_parts: list[str] = []
        projects: list[str] = []
        tags: list[str] = []
        assignees: list[str] = []
        custom_fields: dict[str, str] = {}
        priority: str | None = None
        estimate: str | None = None
        estimate_minutes: int | None = None
        due_date: str | None = None
        created_date: str | None = None
        started_date: str | None = None
        done_date: str | None = None
        planned_date: str | None = None
        paused_date: str | None = None
        recurrence: str | None = None
        warnings: list[str] = []
        indent: int = 0

        for item in tree.children:
            if isinstance(item, TaskState):
                state = item
            elif isinstance(item, Token) and item.type == "INDENT":
                # Calculate indent level (spaces/tabs before task, tabs = 4 spaces)
                indent = len(item.value.replace("\t", "    "))
            elif isinstance(item, Token) and item.type == "PRIORITY":
                # Priority is now structural (directly after checkbox), not from content_item
                priority = item.value[1:-1]  # Strip ()
            elif isinstance(item, tuple):
                kind = item[0]
                if kind == "word":
                    title_parts.append(item[1])
                elif kind == "project":
                    projects.append(item[1])
                elif kind == "tag":
                    tags.append(item[1])
                elif kind == "assignee":
                    assignees.append(item[1])
                elif kind == "priority":
                    # First priority wins
                    if priority is None:
                        priority = item[1]
                elif kind == "duration":
                    estimate = item[1]
                    estimate_minutes = item[2]
                elif kind == "malformed_keyvalue":
                    # Skip malformed fields and record warning
                    warnings.append(f"malformed field '{item[1]}:{item[2]}'")
                elif kind == "keyvalue":
                    key, val = item[1], item[2]
                    if key == "due":
                        due_date = val
                    elif key == "created":
                        created_date = val
                    elif key == "started":
                        started_date = val
                    elif key == "done":
                        done_date = val
                    elif key == "planned":
                        planned_date = val
                    elif key == "paused":
                        paused_date = val
                    elif key == "repeat":
                        recurrence = val
                    else:
                        custom_fields[key] = val

        # Extract line number from tree metadata
        line = tree.meta.line if tree.meta and hasattr(tree.meta, "line") else 0

        # Build title and check if empty
        title = " ".join(title_parts)
        if not title:
            warnings.append("empty title")

        return ParsedTask(
            state=state.value,
            title=title,
            line=line,
            indent=indent,
            warnings=warnings,
            priority=priority,
            estimate=estimate,
            estimate_minutes=estimate_minutes,
            due_date=due_date,
            done_date=done_date,
            planned_date=planned_date,
            paused_date=paused_date,
            created_date=created_date,
            started_date=started_date,
            recurrence=recurrence,
            projects=projects,
            tags=tags,
            assignees=assignees,
            custom_fields=custom_fields,
        )

    @v_args(tree=True)
    def heading(self, tree: Tree[Token]) -> ParsedHeading:
        """Build ParsedHeading from parsed heading."""
        level = 0
        text_parts: list[str] = []
        projects: list[str] = []
        tags: list[str] = []
        assignees: list[str] = []
        custom_fields: dict[str, str] = {}

        for item in tree.children:
            if isinstance(item, Token) and item.type == "HEADING_MARKER":
                level = item.value.count("#")
            elif isinstance(item, tuple):
                kind = item[0]
                if kind == "word":
                    text_parts.append(item[1])
                elif kind == "project":
                    projects.append(item[1])
                elif kind == "tag":
                    tags.append(item[1])
                elif kind == "assignee":
                    assignees.append(item[1])
                elif kind == "keyvalue":
                    key, val = item[1], item[2]
                    custom_fields[key] = val

        # Extract line number from tree metadata
        line = tree.meta.line if tree.meta and hasattr(tree.meta, "line") else 0

        return ParsedHeading(
            level=level,
            text=" ".join(text_parts),
            projects=projects,
            tags=tags,
            assignees=assignees,
            custom_fields=custom_fields,
            line=line,
        )

    @v_args(tree=True)
    def note(self, tree: Tree[Token]) -> ParsedNote:
        """Build ParsedNote from parsed note line."""
        text = ""
        indent = 0

        for item in tree.children:
            if isinstance(item, Token):
                if item.type == "INDENT":
                    indent = len(item.value.replace("\t", "    "))
                elif item.type == "NOTE_TEXT":
                    text = item.value.strip()

        # Extract line number from tree metadata
        line = tree.meta.line if tree.meta and hasattr(tree.meta, "line") else 0

        # Check for #repeat tag and strip it from text
        # (YAML parser treats # as comment start so spec tests show stripped text)
        has_repeat_tag = "#repeat" in text
        if has_repeat_tag:
            text = text.replace("#repeat", "").strip()

        return ParsedNote(
            text=text,
            line=line,
            indent=indent,
            has_repeat_tag=has_repeat_tag,
        )

    def line(self, items: list[Any]) -> ParsedTask | ParsedHeading | ParsedNote | None:
        """Extract task, heading, or note from line, ignore other lines."""
        for item in items:
            if isinstance(item, (ParsedHeading, ParsedTask, ParsedNote)):
                return item
        return None

    def start(self, items: list[Any]) -> list[ParsedTask | ParsedHeading | ParsedNote]:
        """Collect all parsed items, filtering None."""
        return [item for item in items if item is not None]
