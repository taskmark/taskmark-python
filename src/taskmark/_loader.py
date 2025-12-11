"""Load taskmark files with file link support."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from lark import UnexpectedInput

from taskmark._parser import _detect_malformed_tasks, _extract_frontmatter
from taskmark._resolver import InheritanceResolver
from taskmark._transformer import TaskmarkTransformer
from taskmark._types import (
    FileInfo,
    Frontmatter,
    ParsedHeading,
    ParsedTask,
    Task,
    TaskStore,
    Warning,
)
from taskmark._types import ParsedHeading as _ParsedHeading
from taskmark._types import ParsedNote as _ParsedNote
from taskmark._types import ParsedTask as _ParsedTask

if TYPE_CHECKING:
    from lark import Lark

# Pattern for file links: [text](path.md) - Markdown-style
# Must be at start of line (after optional whitespace)
_LINK_PATTERN = re.compile(r"^\s*\[([^\]]+)\]\(([^)]+\.md)\)\s*$")

# Pattern for wiki-style file links: [[file.md]]
# Must be at start of line (after optional whitespace)
_WIKI_LINK_PATTERN = re.compile(r"^\s*\[\[([^\]]+\.md)\]\]\s*$")


def _get_parser() -> Lark:
    """Get the parser instance (import here to avoid circular imports)."""
    from taskmark._parser import _get_parser

    return _get_parser()


def parse_links(content: str) -> list[tuple[int, str, str]]:
    """Extract file links from content.

    Supports both formats:
    - Markdown-style: [text](path.md)
    - Wiki-style: [[path.md]]

    Args:
        content: Markdown content to scan

    Returns:
        List of (line_number, link_text, link_path) tuples
    """
    links: list[tuple[int, str, str]] = []
    for line_num, line in enumerate(content.split("\n"), start=1):
        # Try markdown-style first: [text](path.md)
        match = _LINK_PATTERN.match(line)
        if match:
            links.append((line_num, match.group(1), match.group(2)))
            continue

        # Try wiki-style: [[path.md]]
        wiki_match = _WIKI_LINK_PATTERN.match(line)
        if wiki_match:
            # For wiki links, the filename is used as both text and path
            path = wiki_match.group(1)
            links.append((line_num, path, path))

    return links


def resolve_link_path(link: str, base: Path) -> Path:
    """Resolve a link path relative to a base file.

    Args:
        link: The link path (may be relative or absolute)
        base: The file containing the link

    Returns:
        Resolved absolute path
    """
    link_path = Path(link)
    if link_path.is_absolute():
        return link_path
    return (base.parent / link_path).resolve()


def load_file_tree(
    path: Path,
    minutes_per_day: int,
    resolver: InheritanceResolver,
    loaded: set[Path],
    warnings: list[Warning],
    linked_from: Path | None = None,
    link_line: int | None = None,
    is_root: bool = False,
) -> tuple[list[Task], dict[Path, FileInfo], Frontmatter | None]:
    """Recursively load a file and its linked files.

    Args:
        path: File to load
        minutes_per_day: Minutes in a work day for duration conversion
        resolver: Shared resolver (maintains heading context)
        loaded: Set of already-loaded files (for cycle detection)
        warnings: Accumulator for warnings
        linked_from: File that linked to this one (for FileInfo)
        link_line: Line number of the link (for FileInfo)
        is_root: True if this is the root file (extracts frontmatter)

    Returns:
        Tuple of (tasks, files_dict, frontmatter)
    """
    path = path.resolve()
    frontmatter: Frontmatter | None = None

    # Check for circular link
    if path in loaded:
        warnings.append(
            Warning(
                line=link_line or 0,
                message=f"Circular link detected: {path.name}",
                source_file=str(linked_from) if linked_from else None,
            )
        )
        return [], {}, None

    # Check file exists
    if not path.exists():
        warnings.append(
            Warning(
                line=link_line or 0,
                message=f"Linked file not found: {path}",
                source_file=str(linked_from) if linked_from else None,
            )
        )
        return [], {}, None

    loaded.add(path)

    # Read file content
    original_content = path.read_text(encoding="utf-8")

    # Extract front matter from all files (each file has its own frontmatter)
    content, file_frontmatter, fm_warnings, frontmatter_line_offset = _extract_frontmatter(
        original_content, str(path)
    )
    warnings.extend(fm_warnings)

    # Only set the return frontmatter for root file
    if is_root:
        frontmatter = file_frontmatter

    # Use original content for lines (preserves frontmatter for writing)
    lines = original_content.split("\n")

    # Create FileInfo with its own frontmatter
    file_info = FileInfo(
        path=path,
        content=content,
        lines=lines,
        linked_from=linked_from,
        link_line=link_line,
        frontmatter=file_frontmatter,
    )
    files: dict[Path, FileInfo] = {path: file_info}

    # Detect potential malformed tasks (list items without checkboxes)
    warnings.extend(_detect_malformed_tasks(content, str(path)))

    # Parse the file
    parser = _get_parser()
    transformer = TaskmarkTransformer(minutes_per_day=minutes_per_day)

    # Ensure content ends with newline for grammar
    parse_content = content if content.endswith("\n") else content + "\n"

    tasks: list[Task] = []

    try:
        tree = parser.parse(parse_content)
        items = transformer.transform(tree)

        # Adjust line numbers for frontmatter offset
        # (parser sees content without frontmatter, but we need original line numbers)
        if frontmatter_line_offset > 0:
            adjusted_items: list[_ParsedTask | _ParsedHeading | _ParsedNote] = []
            for item in items:
                if isinstance(item, _ParsedTask):
                    adjusted_items.append(
                        _ParsedTask(
                            state=item.state,
                            title=item.title,
                            line=item.line + frontmatter_line_offset,
                            indent=item.indent,
                            warnings=item.warnings,
                            priority=item.priority,
                            estimate=item.estimate,
                            estimate_minutes=item.estimate_minutes,
                            due_date=item.due_date,
                            done_date=item.done_date,
                            planned_date=item.planned_date,
                            paused_date=item.paused_date,
                            created_date=item.created_date,
                            started_date=item.started_date,
                            recurrence=item.recurrence,
                            projects=item.projects,
                            tags=item.tags,
                            assignees=item.assignees,
                            custom_fields=item.custom_fields,
                        )
                    )
                elif isinstance(item, _ParsedHeading):
                    adjusted_items.append(
                        _ParsedHeading(
                            level=item.level,
                            text=item.text,
                            projects=item.projects,
                            tags=item.tags,
                            assignees=item.assignees,
                            custom_fields=item.custom_fields,
                            line=item.line + frontmatter_line_offset,
                        )
                    )
                elif isinstance(item, _ParsedNote):
                    adjusted_items.append(
                        _ParsedNote(
                            text=item.text,
                            line=item.line + frontmatter_line_offset,
                            indent=item.indent,
                            has_repeat_tag=item.has_repeat_tag,
                        )
                    )
            items = adjusted_items

        # Find link positions in the content
        # Note: parse_links uses stripped content, so adjust line numbers by frontmatter offset
        link_positions = parse_links(content)
        link_map = {
            line_num + frontmatter_line_offset: (text, link_path)
            for line_num, text, link_path in link_positions
        }

        # Process items, inserting linked file contents at link positions
        current_line = 0
        pending_items: list[ParsedTask | ParsedHeading] = []

        for item in items:
            item_line = getattr(item, "line", 0)

            # Check if any links appear between current_line and item_line
            for link_line_num in sorted(link_map.keys()):
                if current_line < link_line_num <= item_line:
                    # Process pending items first
                    for task, line, task_warnings in resolver.process(pending_items, str(path)):
                        for msg in task_warnings:
                            warnings.append(Warning(line=line, message=msg, source_file=str(path)))
                        tasks.append(task)
                    pending_items = []

                    # Load linked file with level offset to preserve parent context
                    _text, link_path = link_map[link_line_num]
                    resolved_path = resolve_link_path(link_path, path)

                    # Save current offset and set new offset based on max level
                    old_offset = resolver._level_offset
                    resolver.set_level_offset(resolver.get_max_level())

                    linked_tasks, linked_files, _ = load_file_tree(
                        resolved_path,
                        minutes_per_day,
                        resolver,
                        loaded,
                        warnings,
                        linked_from=path,
                        link_line=link_line_num,
                    )

                    # Restore offset
                    resolver.set_level_offset(old_offset)

                    tasks.extend(linked_tasks)
                    files.update(linked_files)

                    # Remove processed link
                    del link_map[link_line_num]

            pending_items.append(item)
            current_line = item_line

        # Process any remaining items
        for task, line, task_warnings in resolver.process(pending_items, str(path)):
            for msg in task_warnings:
                warnings.append(Warning(line=line, message=msg, source_file=str(path)))
            tasks.append(task)

        # Process any remaining links after last item
        for link_line_num in sorted(link_map.keys()):
            _text, link_path = link_map[link_line_num]
            resolved_path = resolve_link_path(link_path, path)

            # Save current offset and set new offset based on max level
            old_offset = resolver._level_offset
            resolver.set_level_offset(resolver.get_max_level())

            linked_tasks, linked_files, _ = load_file_tree(
                resolved_path,
                minutes_per_day,
                resolver,
                loaded,
                warnings,
                linked_from=path,
                link_line=link_line_num,
            )

            # Restore offset
            resolver.set_level_offset(old_offset)

            tasks.extend(linked_tasks)
            files.update(linked_files)

    except UnexpectedInput as e:
        warnings.append(
            Warning(
                line=e.line if hasattr(e, "line") else 0,
                message=f"Parse error: {e}",
                source_file=str(path),
            )
        )

    return tasks, files, frontmatter


def build_task_store(
    path: Path | str,
    minutes_per_day: int = 480,
) -> TaskStore:
    """Build a TaskStore from a root file, following all links.

    Args:
        path: Root file path
        minutes_per_day: Minutes in a work day for duration conversion

    Returns:
        TaskStore with all tasks and file metadata
    """
    root = Path(path).resolve()
    resolver = InheritanceResolver()
    loaded: set[Path] = set()
    warnings: list[Warning] = []

    tasks, files, frontmatter = load_file_tree(
        root, minutes_per_day, resolver, loaded, warnings, is_root=True
    )

    return TaskStore(
        root_file=root,
        files=files,
        tasks=tasks,
        warnings=warnings,
        frontmatter=frontmatter,
    )
