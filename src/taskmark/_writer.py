"""File writing logic for task mutations."""

from __future__ import annotations

import tempfile
from collections import defaultdict
from pathlib import Path

from taskmark._types import (
    Frontmatter,
    PendingChange,
    TaskStore,
    WriteResult,
)


def write_updates(store: TaskStore) -> WriteResult:
    """Write all pending changes to files.

    Processes files independently. Within each file, processes
    tasks bottom-up by line number to avoid index drift.
    Each file is written atomically (temp file + rename).

    Args:
        store: TaskStore with pending changes from update()/batch_update()

    Returns:
        WriteResult with list of modified files and stats
    """
    if not store._pending:
        return WriteResult()

    # Group pending changes by file
    by_file = _group_by_file(store._pending)

    result = WriteResult()

    for file_path, changes in by_file.items():
        # Get file info
        file_info = store.files.get(file_path)
        if file_info is None:
            result.files_unchanged.append(file_path)
            continue

        # Get frontmatter for this file from FileInfo
        # Each file has its own frontmatter (no inheritance)
        frontmatter = file_info.frontmatter

        # Write the file
        modified, lines_changed = _write_file(file_path, file_info.lines, changes, frontmatter)

        if modified:
            result.files_modified.append(file_path)
            result.lines_changed += lines_changed
            result.tasks_updated += len(changes)
        else:
            result.files_unchanged.append(file_path)

    # Clear pending changes
    store._pending.clear()

    return result


def _group_by_file(
    pending: dict[tuple[Path, int], PendingChange],
) -> dict[Path, list[tuple[int, PendingChange]]]:
    """Group pending changes by file path.

    Returns:
        Dict mapping file path to list of (line_number, pending_change) tuples
    """
    by_file: dict[Path, list[tuple[int, PendingChange]]] = defaultdict(list)

    for (file_path, line_num), change in pending.items():
        by_file[file_path].append((line_num, change))

    return dict(by_file)


def _write_file(
    file_path: Path,
    original_lines: list[str],
    changes: list[tuple[int, PendingChange]],
    frontmatter: Frontmatter | None = None,
) -> tuple[bool, int]:
    """Write changes to a single file atomically.

    Args:
        file_path: Path to write to
        original_lines: Original file lines (without newlines)
        changes: List of (line_number, pending_change) tuples
        frontmatter: Frontmatter with date_format and timezone for formatting

    Returns:
        (was_modified, lines_changed_count)
    """
    # Sort by line number descending (bottom-up)
    sorted_changes = sorted(changes, key=lambda x: x[0], reverse=True)

    # Copy lines (lines don't have newlines)
    lines = list(original_lines)
    lines_changed = 0

    for line_num, change in sorted_changes:
        # Line numbers are 1-indexed
        idx = line_num - 1
        if idx < 0 or idx >= len(lines):
            continue

        # Generate new line content (without newline)
        new_line = change.task.to_markdown_line(frontmatter=frontmatter)

        # Replace the line
        if lines[idx] != new_line:
            lines[idx] = new_line
            lines_changed += 1

        # Insert new recurring task if present (before the completed task per spec)
        if change.new_recurring_task:
            # Use to_markdown_block to include subtasks and notes
            new_recurring_block = change.new_recurring_task.to_markdown_block(frontmatter=frontmatter)
            new_lines = new_recurring_block.split("\n")
            # Insert before the current line (new task comes first)
            for i, new_line in enumerate(new_lines):
                lines.insert(idx + i, new_line)
            lines_changed += len(new_lines)

    if lines_changed == 0:
        return False, 0

    # Atomic write: temp file + rename
    # Join lines with newlines to reconstruct the file
    _atomic_write(file_path, lines)

    return True, lines_changed


def _atomic_write(file_path: Path, lines: list[str]) -> None:
    """Write lines to file atomically using temp file + rename.

    Args:
        file_path: Target file path
        lines: Lines without newlines (will be joined with \\n)
    """
    # Write to temp file in same directory
    parent = file_path.parent
    with tempfile.NamedTemporaryFile(
        mode="w",
        dir=parent,
        delete=False,
        suffix=".tmp",
        encoding="utf-8",
    ) as f:
        # Join lines with newlines to reconstruct file content
        content = "\n".join(lines)
        f.write(content)
        temp_path = Path(f.name)

    # Rename temp to target (atomic on POSIX)
    temp_path.replace(file_path)
