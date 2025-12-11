"""Type definitions for taskmark."""

from __future__ import annotations

import dataclasses
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, ClassVar, overload


class TaskState(StrEnum):
    """Task completion states."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"


class ParseError(Exception):
    """Raised when parsing fails or warnings exist in strict mode."""


@dataclass
class Note:
    """A note attached to a task (non-checkbox list item)."""

    text: str
    file: Path | None = None
    line: int | None = None
    has_repeat_tag: bool = False


@dataclass
class Task:
    """Task representation with dict-like access to content fields.

    Content fields are accessible via dict interface: task["title"], dict(task)
    Location and provenance fields are accessible via attributes only.
    """

    # Required fields
    state: str
    title: str

    # Optional metadata
    priority: str | None = None
    estimate: str | None = None  # Raw string like "4h", "30m", "2d"
    estimate_minutes: int | None = None  # Computed minutes from estimate
    due_date: str | None = None
    done_date: str | None = None
    planned_date: str | None = None
    paused_date: str | None = None
    created_date: str | None = None
    started_date: str | None = None
    recurrence: str | None = None

    # List fields
    assignees: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    custom_fields: dict[str, str] = field(default_factory=dict)

    # Project hierarchy as path string: "company/dept/team"
    project_path: str | None = None

    # Nested subtasks
    subtasks: list[Task] = field(default_factory=list)

    # Notes (non-checkbox list items under this task)
    notes: list[Note] = field(default_factory=list)

    # Location info (attribute access only)
    file: Path | None = None
    line: int | None = None
    indent: int = 0

    # Provenance fields (attribute access only)
    inherited_project_path: str | None = None
    explicit_project_path: str | None = None
    inherited_tags: list[str] = field(default_factory=list)
    explicit_tags: list[str] = field(default_factory=list)
    inherited_assignees: list[str] = field(default_factory=list)
    explicit_assignees: list[str] = field(default_factory=list)
    inherited_custom_fields: dict[str, str] = field(default_factory=dict)
    explicit_custom_fields: dict[str, str] = field(default_factory=dict)

    # ─────────────────────────────────────────────────────────────
    # Field Categories
    # ─────────────────────────────────────────────────────────────

    _CONTENT_FIELDS: ClassVar[tuple[str, ...]] = (
        "state",
        "title",
        "priority",
        "due_date",
        "planned_date",
        "estimate",
        "estimate_minutes",
        "recurrence",
        "created_date",
        "started_date",
        "done_date",
        "paused_date",
        "assignees",
        "project_path",
        "tags",
        "custom_fields",
        "subtasks",
        "notes",
    )

    _LOCATION_FIELDS: ClassVar[tuple[str, ...]] = ("file", "line", "indent")

    _PROVENANCE_FIELDS: ClassVar[tuple[str, ...]] = (
        "inherited_project_path",
        "explicit_project_path",
        "inherited_tags",
        "explicit_tags",
        "inherited_assignees",
        "explicit_assignees",
        "inherited_custom_fields",
        "explicit_custom_fields",
    )

    # ─────────────────────────────────────────────────────────────
    # Dict-like Interface (content fields only)
    # ─────────────────────────────────────────────────────────────

    def __getitem__(self, key: str) -> Any:
        """Get content field by key."""
        if key not in self._CONTENT_FIELDS:
            raise KeyError(key)
        return getattr(self, key)

    def __iter__(self) -> Iterator[str]:
        """Iterate over content field names."""
        return iter(self._CONTENT_FIELDS)

    def __len__(self) -> int:
        """Number of content fields."""
        return len(self._CONTENT_FIELDS)

    def __contains__(self, key: object) -> bool:
        """Check if key is a content field."""
        return key in self._CONTENT_FIELDS

    def keys(self) -> tuple[str, ...]:
        """Content field names."""
        return self._CONTENT_FIELDS

    def values(self) -> tuple[Any, ...]:
        """Content field values."""
        return tuple(getattr(self, f) for f in self._CONTENT_FIELDS)

    def items(self) -> tuple[tuple[str, Any], ...]:
        """Content field (name, value) pairs."""
        return tuple((f, getattr(self, f)) for f in self._CONTENT_FIELDS)

    @overload
    def get(self, key: str) -> Any: ...
    @overload
    def get(self, key: str, default: Any) -> Any: ...

    def get(self, key: str, default: Any = None) -> Any:
        """Get content field by key with default."""
        if key not in self._CONTENT_FIELDS:
            return default
        return getattr(self, key)

    # ─────────────────────────────────────────────────────────────
    # Equality Methods
    # ─────────────────────────────────────────────────────────────

    def content_eq(self, other: Task) -> bool:
        """Compare by semantic content only (ignores provenance & location)."""
        if not isinstance(other, Task):
            return False
        for fname in self._CONTENT_FIELDS:
            if fname == "subtasks":
                self_subs = getattr(self, fname)
                other_subs = getattr(other, fname)
                if len(self_subs) != len(other_subs):
                    return False
                if not all(s.content_eq(o) for s, o in zip(self_subs, other_subs, strict=True)):
                    return False
            elif getattr(self, fname) != getattr(other, fname):
                return False
        return True

    def content_hash(self) -> int:
        """Hash based on content only - for deduplication."""

        def _hashable(v: Any) -> Any:
            if isinstance(v, list):
                return tuple(v)
            if isinstance(v, dict):
                return tuple(sorted(v.items()))
            return v

        return hash(
            tuple(_hashable(getattr(self, f)) for f in self._CONTENT_FIELDS if f != "subtasks")
        )

    def identical_to(self, other: Task) -> bool:
        """Strict equality including provenance and location."""
        if not isinstance(other, Task):
            return False
        return dataclasses.asdict(self) == dataclasses.asdict(other)

    # ─────────────────────────────────────────────────────────────
    # Serialization
    # ─────────────────────────────────────────────────────────────

    def to_dict(
        self,
        include_location: bool = False,
        include_provenance: bool = False,
        exclude_empty: bool = True,
    ) -> dict[str, Any]:
        """Serialize to dict.

        Args:
            include_location: Include file, line, indent fields
            include_provenance: Include inherited_*/explicit_* fields
            exclude_empty: Omit None values and empty lists/dicts
        """
        fields: list[str] = list(self._CONTENT_FIELDS)
        if include_location:
            fields.extend(self._LOCATION_FIELDS)
        if include_provenance:
            fields.extend(self._PROVENANCE_FIELDS)

        result: dict[str, Any] = {}

        for fname in fields:
            value = getattr(self, fname)

            if exclude_empty:
                if value is None:
                    continue
                if isinstance(value, (list, dict)) and not value:
                    continue

            if fname == "subtasks" and value:
                value = [
                    t.to_dict(include_location, include_provenance, exclude_empty) for t in value
                ]

            if isinstance(value, Path):
                value = str(value)

            result[fname] = value

        return result

    # ─────────────────────────────────────────────────────────────
    # Markdown Serialization
    # ─────────────────────────────────────────────────────────────

    def to_markdown(
        self,
        use_explicit_only: bool = True,
        frontmatter: Frontmatter | None = None,
    ) -> str:
        """Serialize task to markdown (without indent/bullet).

        Args:
            use_explicit_only: Use explicit fields only (not inherited)
            frontmatter: Frontmatter with date_format and timezone for formatting
        """
        from taskmark._dates import format_date

        parts: list[str] = []

        checkbox = STATE_TO_CHECKBOX.get(self.state, "[ ]")
        parts.append(checkbox)

        # Priority comes after checkbox (for all states)
        if self.priority:
            parts.append(f"({self.priority})")

        # Title comes after checkbox/priority
        # Escape special markers in title to prevent re-parsing as metadata
        parts.append(self._escape_title(self.title))

        # Order: project, assignees, tags, estimate (per spec)
        proj_path = self.explicit_project_path if use_explicit_only else self.project_path
        if proj_path:
            parts.append(f"+{proj_path}")

        assignees = self.explicit_assignees if use_explicit_only else self.assignees
        for assignee in assignees:
            parts.append(f"@{assignee}")

        tags = self.explicit_tags if use_explicit_only else self.tags
        for tag in sorted(tags):  # Alphabetically sorted per spec
            parts.append(f"#{tag}")

        if self.estimate_minutes:
            parts.append(self._format_duration(self.estimate_minutes))

        # Recurrence comes before dates per spec
        if self.recurrence:
            parts.append(self._format_keyvalue("repeat", self.recurrence))

        # Dates in spec order: created, planned, started, paused, due, done
        if self.created_date:
            formatted = format_date(self.created_date, frontmatter)
            parts.append(self._format_keyvalue("created", formatted))
        if self.planned_date:
            formatted = format_date(self.planned_date, frontmatter)
            parts.append(self._format_keyvalue("planned", formatted))
        if self.started_date:
            formatted = format_date(self.started_date, frontmatter)
            parts.append(self._format_keyvalue("started", formatted))
        if self.paused_date:
            formatted = format_date(self.paused_date, frontmatter)
            parts.append(self._format_keyvalue("paused", formatted))
        if self.due_date:
            formatted = format_date(self.due_date, frontmatter)
            parts.append(self._format_keyvalue("due", formatted))
        if self.done_date:
            formatted = format_date(self.done_date, frontmatter)
            parts.append(self._format_keyvalue("done", formatted))

        custom = self.explicit_custom_fields if use_explicit_only else self.custom_fields
        for key in sorted(custom.keys()):  # Alphabetically sorted per spec
            parts.append(self._format_keyvalue(key, custom[key]))

        return " ".join(parts)

    @staticmethod
    def _format_keyvalue(key: str, value: str) -> str:
        """Format a key:value pair with proper quoting/brackets.

        Rules:
        - URLs (http:// or https://) use angle brackets: url:<https://...>
        - Dates (ISO format like 2024-03-20 or 2024-03-20T09:00Z) unquoted
        - Simple alphanumeric values unquoted
        - Everything else quoted
        """
        import re

        # URLs get angle brackets
        if value.startswith(("http://", "https://")):
            return f"{key}:<{value}>"

        # ISO date/datetime patterns are unquoted
        # Matches: 2024-03-20, 2024-03-20T09:00, 2024-03-20T09:00:30, 2024-03-20T09:00Z, 2024-03-20T09:00+05:00
        if re.match(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:\d{2})?)?$", value):
            return f"{key}:{value}"

        # Simple alphanumeric values (with dots for versions) unquoted
        if re.match(r"^[\w.]+$", value):
            return f"{key}:{value}"

        # Quote values with special characters
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'{key}:"{escaped}"'

    @staticmethod
    def _escape_title(title: str) -> str:
        """Escape special markers in title to prevent re-parsing as metadata.

        Escapes @, #, +, ~ when preceded by whitespace (word boundary).
        Also escapes : when it could form a key:value pattern.
        """
        import re

        # Escape markers at word boundaries: space+marker -> space+backslash+marker
        # This prevents @user, #tag, +project, ~estimate from being re-parsed
        result = re.sub(r"(\s)([@#+~])", r"\1\\\2", title)

        # Also escape at start of title
        if result and result[0] in "@#+~":
            result = "\\" + result

        # Escape colons that could form key:value patterns (word:word)
        # But NOT colons in URLs or time formats
        result = re.sub(r"(\w):(?=\w)", r"\1\\:", result)

        return result

    def to_markdown_line(
        self,
        use_explicit_only: bool = True,
        frontmatter: Frontmatter | None = None,
    ) -> str:
        """Serialize task to full markdown line with indent and bullet.

        Note: self.indent is the character count of whitespace, not the number of levels.
        """
        indent = " " * self.indent
        return f"{indent}- {self.to_markdown(use_explicit_only, frontmatter)}"

    def to_markdown_block(
        self,
        use_explicit_only: bool = True,
        frontmatter: Frontmatter | None = None,
    ) -> str:
        """Serialize task with all subtasks and notes to markdown lines."""
        lines = [self.to_markdown_line(use_explicit_only, frontmatter)]

        # Subtasks
        for subtask in self.subtasks:
            lines.append(subtask.to_markdown_block(use_explicit_only, frontmatter))

        # Notes (indent is self.indent + 2 since each level is 2 spaces)
        for note in self.notes:
            note_indent = " " * (self.indent + 2)
            # Add #repeat tag back if has_repeat_tag
            text = f"{note.text} #repeat" if note.has_repeat_tag else note.text
            lines.append(f"{note_indent}- {text}")

        return "\n".join(lines)

    @staticmethod
    def _format_duration(minutes: int) -> str:
        """Format minutes as ~Xh or ~Xm."""
        if minutes >= 60:
            hours = minutes // 60
            mins = minutes % 60
            if mins == 0:
                return f"~{hours}h"
            return f"~{hours}h{mins}m"
        return f"~{minutes}m"


@dataclass
class Warning:
    """Parse warning with location."""

    line: int
    message: str
    source_file: str | None = None


@dataclass
class FileInfo:
    """Metadata about a parsed file."""

    path: Path
    content: str
    lines: list[str]
    linked_from: Path | None = None
    link_line: int | None = None
    frontmatter: Frontmatter | None = None


@dataclass
class Frontmatter:
    """YAML front matter metadata."""

    timezone: str | None = None
    locale: str | None = None
    datetime_format: str | None = None


@dataclass
class TaskStore:
    """Parse result containing tasks, warnings, and file metadata.

    Iterable over tasks: `for task in store`
    """

    tasks: list[Task] = field(default_factory=list)
    warnings: list[Warning] = field(default_factory=list)
    files: dict[Path, FileInfo] = field(default_factory=dict)
    root_file: Path | None = None
    frontmatter: Frontmatter | None = None

    # Pending changes for write_updates() - keyed by (file_path, line_number)
    _pending: dict[tuple[Path, int], PendingChange] = field(default_factory=dict, repr=False)

    # ─────────────────────────────────────────────────────────────
    # Iterable Interface
    # ─────────────────────────────────────────────────────────────

    def __iter__(self) -> Iterator[Task]:
        """Iterate over tasks."""
        return iter(self.tasks)

    def __len__(self) -> int:
        """Number of tasks."""
        return len(self.tasks)

    @overload
    def __getitem__(self, idx: int) -> Task: ...
    @overload
    def __getitem__(self, idx: slice) -> list[Task]: ...

    def __getitem__(self, idx: int | slice) -> Task | list[Task]:
        """Get task by index."""
        return self.tasks[idx]

    # ─────────────────────────────────────────────────────────────
    # Warnings
    # ─────────────────────────────────────────────────────────────

    @property
    def is_clean(self) -> bool:
        """True if no warnings."""
        return len(self.warnings) == 0

    def check(self) -> None:
        """Raise ParseError if there are warnings."""
        if self.warnings:
            messages = [w.message for w in self.warnings]
            raise ParseError(f"Parse warnings: {messages}")


# ─────────────────────────────────────────────────────────────
# Internal Types (not exported)
# ─────────────────────────────────────────────────────────────


@dataclass
class ParsedTask:
    """Intermediate task representation during parsing."""

    state: str
    title: str
    line: int
    indent: int = 0
    warnings: list[str] = field(default_factory=list)

    priority: str | None = None
    estimate: str | None = None  # Raw string like "4h", "30m"
    estimate_minutes: int | None = None  # Computed minutes
    due_date: str | None = None
    done_date: str | None = None
    planned_date: str | None = None
    paused_date: str | None = None
    created_date: str | None = None
    started_date: str | None = None
    recurrence: str | None = None
    projects: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    assignees: list[str] = field(default_factory=list)
    custom_fields: dict[str, str] = field(default_factory=dict)


@dataclass
class ParsedHeading:
    """A parsed heading with metadata."""

    level: int
    text: str
    line: int
    projects: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    assignees: list[str] = field(default_factory=list)
    custom_fields: dict[str, str] = field(default_factory=dict)


@dataclass
class ParsedNote:
    """A parsed note (non-checkbox list item)."""

    text: str
    line: int
    indent: int = 0
    has_repeat_tag: bool = False


# ─────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────

CHECKBOX_TO_STATE: dict[str, TaskState] = {
    "[ ]": TaskState.OPEN,
    "[.]": TaskState.IN_PROGRESS,
    "[x]": TaskState.DONE,
    "[X]": TaskState.DONE,
    "[-]": TaskState.CANCELLED,
    "[!]": TaskState.BLOCKED,
}

STATE_TO_CHECKBOX: dict[str, str] = {
    "open": "[ ]",
    "in_progress": "[.]",
    "done": "[x]",
    "cancelled": "[-]",
    "blocked": "[!]",
}


# ─────────────────────────────────────────────────────────────
# Mutation Types
# ─────────────────────────────────────────────────────────────


class _Remove:
    """Sentinel indicating a field should be removed."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "REMOVE"


REMOVE = _Remove()
"""Sentinel value to remove a field. Use `is REMOVE` for comparison."""


@dataclass
class TaskChanges:
    """Change instructions for a task.

    All fields default to None (no change).
    Set a field to REMOVE to clear it.
    Set a field to a value to update it.

    For list fields (tags, assignees): set the complete new list.
    """

    state: str | None | _Remove = None
    title: str | None = None  # Cannot be removed
    priority: str | None | _Remove = None
    estimate_minutes: int | None | _Remove = None
    due_date: str | None | _Remove = None
    done_date: str | None | _Remove = None
    planned_date: str | None | _Remove = None
    paused_date: str | None | _Remove = None
    created_date: str | None | _Remove = None
    started_date: str | None | _Remove = None
    recurrence: str | None | _Remove = None

    # Project path: hierarchical project as "path/to/project"
    project_path: str | None | _Remove = None

    # List fields: set to new complete list (None = no change, [] = clear)
    tags: list[str] | None = None
    assignees: list[str] | None = None
    custom_fields: dict[str, str] | None = None

    # Subtasks: set to new complete list (None = no change)
    subtasks: list[Task] | None = None


@dataclass
class TaskUpdateSpec:
    """Specification for a single update in a batch."""

    title: str
    project: str | None
    changes: TaskChanges


class UpdateStatus(StrEnum):
    """Status of an update operation."""

    SUCCESS = "success"
    PARTIAL = "partial"
    FAIL = "fail"


@dataclass
class RejectedChange:
    """A change that was rejected."""

    field: str
    reason: str
    attempted_value: Any


@dataclass
class UpdateResult:
    """Result of a single update operation."""

    status: UpdateStatus
    task: Task | None = None
    error: str | None = None
    rejected: list[RejectedChange] = field(default_factory=list)


@dataclass
class BatchUpdateResult:
    """Result of a batch update operation."""

    total: int
    succeeded: int
    partial: int
    failed: int
    results: list[UpdateResult] = field(default_factory=list)


@dataclass
class WriteResult:
    """Result of writing updates to files."""

    files_modified: list[Path] = field(default_factory=list)
    files_unchanged: list[Path] = field(default_factory=list)
    tasks_updated: int = 0
    lines_changed: int = 0


@dataclass
class PendingChange:
    """A pending change to be written.

    Tracks a modified task and optional new recurring task to insert.
    """

    task: Task
    new_recurring_task: Task | None = None


# ─────────────────────────────────────────────────────────────
# State Machine
# ─────────────────────────────────────────────────────────────


@dataclass
class StateTransition:
    """A state transition with its side effects.

    Attributes:
        from_state: Source state (or "*" for any state)
        to_state: Target state
        on_enter: Action to run when entering the target state.
                  Receives (task, today) and returns optional new Task.
        on_exit: Action to run when leaving the source state.
                 Receives (task, today) and returns None.
    """

    from_state: str
    to_state: str
    on_enter: TransitionAction | None = None
    on_exit: TransitionAction | None = None


# Type alias for transition actions
TransitionAction = Any  # Callable[[Task, str], Task | None] - using Any to avoid forward ref issues


@dataclass
class StateMachine:
    """Explicit state machine for task state transitions.

    Defines valid transitions and their associated side effects.
    Transitions can be from a specific state or from any state ("*").

    Example:
        machine = StateMachine(transitions=[
            StateTransition("*", "done", on_enter=set_done_date),
            StateTransition("done", "open", on_exit=clear_done_date),
        ])

        new_task = machine.transition(task, "open", "done", today)
    """

    transitions: list[StateTransition] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Build lookup table for O(1) transition lookup."""
        self._lookup: dict[tuple[str, str], StateTransition] = {}
        self._wildcard_lookup: dict[str, StateTransition] = {}

        for t in self.transitions:
            if t.from_state == "*":
                self._wildcard_lookup[t.to_state] = t
            else:
                self._lookup[(t.from_state, t.to_state)] = t

    def get_transition(self, from_state: str, to_state: str) -> StateTransition | None:
        """Get the transition definition for a state change.

        Returns:
            StateTransition if valid, None if transition not allowed.
        """
        # Try exact match first
        if (from_state, to_state) in self._lookup:
            return self._lookup[(from_state, to_state)]
        # Fall back to wildcard
        if to_state in self._wildcard_lookup:
            return self._wildcard_lookup[to_state]
        return None

    def is_valid(self, from_state: str, to_state: str) -> bool:
        """Check if a transition is valid."""
        return self.get_transition(from_state, to_state) is not None

    def apply(
        self,
        task: Task,
        from_state: str,
        to_state: str,
        today: str,
    ) -> Task | None:
        """Apply a state transition with side effects.

        Args:
            task: The task being transitioned (will be mutated)
            from_state: Previous state
            to_state: New state
            today: Today's date string for date fields

        Returns:
            New recurring task if created by the transition, else None.

        Note:
            The task.state should already be set to to_state before calling.
            This method handles the side effects only.
        """
        transition = self.get_transition(from_state, to_state)
        if transition is None:
            return None

        new_task: Task | None = None

        # Run exit action for leaving the old state
        if transition.on_exit is not None:
            transition.on_exit(task, today)

        # Run enter action for entering the new state
        if transition.on_enter is not None:
            result = transition.on_enter(task, today)
            if result is not None:
                new_task = result

        return new_task

    def valid_transitions_from(self, state: str) -> list[str]:
        """Get all valid target states from a given state."""
        targets: list[str] = []
        # Add explicit transitions
        for from_s, to_s in self._lookup:
            if from_s == state:
                targets.append(to_s)
        # Add wildcard transitions
        targets.extend(self._wildcard_lookup.keys())
        return list(dict.fromkeys(targets))  # Dedupe preserving order
