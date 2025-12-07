"""Golden file tests for taskmark parser.

Structure:
    tests/golden/
        parse/              <- Parse-only tests
            basic/          <- Task states, simple parsing, subtasks
            metadata/       <- Projects, tags, assignees, dates, custom fields
            inheritance/    <- Heading inheritance, tracking
            multifile/      <- File links, circular detection
            realworld/      <- Realistic taskmark files
        mutate/             <- Mutation tests (input -> mutation -> expected)

Each parse test is a directory containing:
    input.md        - The markdown to parse
    expected.yaml   - Expected TaskStore structure
    linked_*.md     - Optional linked files for multifile tests

Each mutation test is a directory containing:
    input.md        - Starting markdown
    mutation.yaml   - Mutation specification
    expected.md     - Expected markdown after mutation
    linked_*.md     - Optional linked files
    expected_*.md   - Optional expected linked files after mutation
"""

import tempfile
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

import taskmark

GOLDEN_DIR = Path(__file__).parent
PARSE_DIR = GOLDEN_DIR / "parse"
MUTATE_DIR = GOLDEN_DIR / "mutate"

# Categories within parse/
PARSE_CATEGORIES = [
    "basic",
    "metadata",
    "inheritance",
    "realworld",
    "multifile",
    "edge_cases",
    "spec_compliance",
]


def discover_parse_tests() -> list[tuple[str, Path]]:
    """Discover all parse tests from parse/ directory."""
    tests = []
    if not PARSE_DIR.exists():
        return tests

    for category in PARSE_CATEGORIES:
        category_dir = PARSE_DIR / category
        if not category_dir.exists():
            continue

        for test_dir in sorted(category_dir.iterdir()):
            if not test_dir.is_dir() or test_dir.name.startswith("_"):
                continue

            input_md = test_dir / "input.md"
            expected_yaml = test_dir / "expected.yaml"

            if input_md.exists() and expected_yaml.exists():
                test_id = f"parse/{category}/{test_dir.name}"
                tests.append((test_id, test_dir))

    return tests


def discover_mutation_tests() -> list[tuple[str, Path]]:
    """Discover all mutation tests from mutate/ directory."""
    tests = []
    if not MUTATE_DIR.exists():
        return tests

    # Walk all subdirectories looking for mutation.yaml
    for category_dir in sorted(MUTATE_DIR.iterdir()):
        if not category_dir.is_dir() or category_dir.name.startswith("_"):
            continue

        for test_dir in sorted(category_dir.iterdir()):
            if not test_dir.is_dir() or test_dir.name.startswith("_"):
                continue

            mutation_yaml = test_dir / "mutation.yaml"
            if mutation_yaml.exists():
                test_id = f"mutate/{category_dir.name}/{test_dir.name}"
                tests.append((test_id, test_dir))

    return tests


def task_to_dict(task: Any) -> dict[str, Any]:
    """Convert Task dataclass to dict for comparison."""
    if is_dataclass(task) and not isinstance(task, type):
        d = asdict(task)
        # Remove None values and empty lists/dicts for cleaner comparison
        result = {}
        for k, v in d.items():
            if v is None:
                continue
            if isinstance(v, list) and len(v) == 0:
                continue
            if isinstance(v, dict) and len(v) == 0:
                continue
            if k == "subtasks" and v:
                result[k] = [task_to_dict(s) for s in task.subtasks]
            else:
                result[k] = v
        return result
    elif isinstance(task, dict):
        return task
    else:
        raise TypeError(f"Expected Task or dict, got {type(task)}")


def normalize(task: dict[str, Any], include_provenance: bool = True) -> dict[str, Any]:
    """Normalize task for comparison.

    Args:
        task: Task dict to normalize
        include_provenance: Whether to include inherited_*/explicit_* fields
    """
    # Fields to always exclude from comparison (location info)
    exclude_fields = {"source", "file", "line", "indent"}

    # Provenance fields - only include if explicitly requested
    provenance_fields = {
        "inherited_projects",
        "explicit_projects",
        "inherited_tags",
        "explicit_tags",
        "inherited_assignees",
        "explicit_assignees",
        "inherited_custom_fields",
        "explicit_custom_fields",
    }

    if not include_provenance:
        exclude_fields |= provenance_fields

    result = {k: v for k, v in task.items() if k not in exclude_fields}

    # Sort list fields for stable comparison
    for key in (
        "projects",
        "tags",
        "assignees",
        "inherited_projects",
        "explicit_projects",
        "inherited_tags",
        "explicit_tags",
        "inherited_assignees",
        "explicit_assignees",
    ):
        if key in result and isinstance(result[key], list):
            result[key] = sorted(result[key])

    # Recursively normalize subtasks
    if "subtasks" in result:
        result["subtasks"] = [normalize(t, include_provenance) for t in result["subtasks"]]

    return result


def diff(actual: dict[str, Any], expected: dict[str, Any]) -> str:
    """Generate readable diff between two tasks."""
    lines = []
    keys = sorted(set(actual) | set(expected))
    for key in keys:
        a, e = actual.get(key, "<missing>"), expected.get(key, "<missing>")
        if a != e:
            lines.append(f"  {key}: {a!r} != {e!r}")
    return "\n".join(lines)


def has_provenance_fields(expected: dict[str, Any]) -> bool:
    """Check if expected output uses provenance fields."""
    provenance_keys = {
        "inherited_projects",
        "explicit_projects",
        "inherited_tags",
        "explicit_tags",
        "inherited_assignees",
        "explicit_assignees",
        "inherited_custom_fields",
        "explicit_custom_fields",
    }
    for task in expected.get("tasks", []):
        if any(k in task for k in provenance_keys):
            return True
    return False


def check_warnings(actual_warnings: list, expected_warnings: list) -> None:
    """Check that actual warnings match expected warnings."""
    assert len(actual_warnings) == len(expected_warnings), (
        f"Warning count: {len(actual_warnings)} != {len(expected_warnings)}"
    )

    for i, (actual, expected) in enumerate(zip(actual_warnings, expected_warnings, strict=True)):
        # Check message
        expected_msg = expected.get("message", "")
        assert expected_msg in actual.message, (
            f"Warning {i + 1} message: expected {expected_msg!r} in {actual.message!r}"
        )

        # Check line if specified
        if "line" in expected:
            assert actual.line == expected["line"], (
                f"Warning {i + 1} line: expected {expected['line']}, got {actual.line}"
            )

        # Check file if specified
        if "file" in expected:
            expected_file = expected["file"]
            actual_file = actual.source_file or ""
            assert expected_file in actual_file, (
                f"Warning {i + 1} file: expected {expected_file!r} in {actual_file!r}"
            )


def _load_meta(test_dir: Path) -> dict[str, Any]:
    """Load test metadata from _meta.yaml if it exists."""
    meta_file = test_dir / "_meta.yaml"
    if meta_file.exists():
        with meta_file.open() as f:
            return yaml.safe_load(f) or {}
    return {}


def run_parse_test(test_dir: Path) -> None:
    """Run a parse golden test.

    For multifile tests, we copy files to a temp directory and strip
    the linked_ prefix so file links work naturally.
    """
    input_md = test_dir / "input.md"
    expected_yaml = test_dir / "expected.yaml"

    # Check if this is a multifile test (has linked_*.md files or _meta.yaml)
    linked_files = list(test_dir.glob("linked_*.md"))
    meta = _load_meta(test_dir)

    if linked_files or meta:
        # Multifile test: copy to temp dir with proper names
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)

            # Determine entry point name (default to input.md if not specified)
            entry_point_name = meta.get("entry_point", "input.md")

            # Copy input.md as the entry point name, updating links
            content = input_md.read_text()
            for linked in linked_files:
                dest_name = linked.name.replace("linked_", "")
                content = content.replace(f"]({linked.name})", f"]({dest_name})")
            (tmpdir / entry_point_name).write_text(content)

            # Copy linked files, stripping linked_ prefix in names and content
            for linked in linked_files:
                dest_name = linked.name.replace("linked_", "")
                content = linked.read_text()
                # Update any links to other linked files
                for other_linked in linked_files:
                    other_dest = other_linked.name.replace("linked_", "")
                    content = content.replace(f"]({other_linked.name})", f"]({other_dest})")
                (tmpdir / dest_name).write_text(content)

            # Load from temp dir using the entry point
            result = taskmark.load(tmpdir / entry_point_name)

            # Run assertions
            _assert_parse_result(result, expected_yaml, tmpdir)
    else:
        # Single file test: load directly
        result = taskmark.load(input_md)
        _assert_parse_result(result, expected_yaml, test_dir)


def _assert_parse_result(result: taskmark.TaskStore, expected_yaml: Path, base_dir: Path) -> None:
    """Assert parse result matches expected."""
    with expected_yaml.open() as f:
        expected = yaml.safe_load(f)

    # Only include provenance fields if the expected output has them
    include_provenance = has_provenance_fields(expected)

    actual_tasks = [normalize(task_to_dict(t), include_provenance) for t in result.tasks]
    expected_tasks = [normalize(t, include_provenance) for t in expected.get("tasks", [])]

    assert len(actual_tasks) == len(expected_tasks), (
        f"Task count: {len(actual_tasks)} != {len(expected_tasks)}"
    )

    for i, (actual, exp) in enumerate(zip(actual_tasks, expected_tasks, strict=True)):
        assert actual == exp, f"Task {i + 1}:\n{diff(actual, exp)}"

    # Check warnings if specified
    if "warnings" in expected:
        check_warnings(result.warnings, expected["warnings"])

    # Check frontmatter if specified
    if "frontmatter" in expected:
        fm = result.frontmatter
        if fm is None:
            actual_frontmatter = None
        else:
            # Convert Frontmatter to dict, excluding None values
            actual_frontmatter = {}
            if fm.timezone is not None:
                actual_frontmatter["timezone"] = fm.timezone
            if fm.locale is not None:
                actual_frontmatter["locale"] = fm.locale
            if fm.date_format is not None:
                actual_frontmatter["date_format"] = fm.date_format
        expected_frontmatter = expected["frontmatter"]
        assert actual_frontmatter == expected_frontmatter, (
            f"Frontmatter mismatch:\n"
            f"  expected: {expected_frontmatter}\n"
            f"  actual: {actual_frontmatter}"
        )


def run_mutation_test(test_dir: Path) -> None:
    """Run a mutation golden test.

    1. Copy input files to temp directory
    2. Load and apply mutation
    3. Write changes
    4. Compare output files to expected
    """
    input_md = test_dir / "input.md"
    mutation_yaml = test_dir / "mutation.yaml"
    expected_md = test_dir / "expected.md"

    with mutation_yaml.open() as f:
        spec = yaml.safe_load(f)

    options = spec.get("options", {})

    # Copy all input files to temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Get linked files
        linked_files = list(test_dir.glob("linked_*.md"))

        # Copy input.md, updating links to strip linked_ prefix
        content = input_md.read_text()
        for linked in linked_files:
            dest_name = linked.name.replace("linked_", "")
            content = content.replace(f"]({linked.name})", f"]({dest_name})")
        (tmpdir / "input.md").write_text(content)

        # Copy linked files, stripping linked_ prefix in names and updating links
        for linked in linked_files:
            dest_name = linked.name.replace("linked_", "")
            content = linked.read_text()
            # Update any links to other linked files
            for other_linked in linked_files:
                other_dest = other_linked.name.replace("linked_", "")
                content = content.replace(f"]({other_linked.name})", f"]({other_dest})")
            (tmpdir / dest_name).write_text(content)

        # Load the store
        store = taskmark.load(tmpdir / "input.md")

        # Support both single mutation and batch mutations
        if "mutations" in spec:
            # Batch mode: list of {target, changes, expected_result?}
            mutations = spec["mutations"]
        else:
            # Single mode: wrap in list for uniform processing
            mutations = [
                {
                    "target": spec.get("target", {}),
                    "changes": spec.get("changes", {}),
                    "expected_result": spec.get("expected_result"),
                }
            ]

        # Apply all mutations
        for i, mutation in enumerate(mutations):
            target = mutation.get("target", {})
            changes_dict = mutation.get("changes", {})

            # Convert "REMOVE" strings to REMOVE sentinel
            for key, value in list(changes_dict.items()):
                if value == "REMOVE":
                    changes_dict[key] = taskmark.REMOVE

            # Build TaskChanges from dict
            changes = taskmark.TaskChanges(**changes_dict)

            # Call update with optional fixed date
            if "today" in options:
                result = taskmark.update(
                    store,
                    title=target.get("title"),
                    project=target.get("project"),
                    changes=changes,
                    today=options["today"],
                )
            else:
                result = taskmark.update(
                    store,
                    title=target.get("title"),
                    project=target.get("project"),
                    changes=changes,
                )

            # Check expected result if specified for this mutation
            expected_result = mutation.get("expected_result")
            if expected_result:
                assert result.status.value == expected_result.get("status", "success"), (
                    f"Mutation {i + 1}: Expected status {expected_result.get('status')}, "
                    f"got {result.status.value}"
                )
                if "error" in expected_result:
                    assert expected_result["error"] in (result.error or ""), (
                        f"Mutation {i + 1}: Expected error containing "
                        f"{expected_result['error']!r}, got {result.error!r}"
                    )

        # Skip file comparison if requested (for error-only tests)
        if options.get("skip_write", False):
            return

        # Write changes to disk
        taskmark.write_updates(store)

        # Compare input.md output
        if expected_md.exists():
            actual_content = (tmpdir / "input.md").read_text()
            expected_content = expected_md.read_text()
            assert actual_content == expected_content, (
                f"Output mismatch for input.md:\n"
                f"--- expected ---\n{expected_content}\n"
                f"--- actual ---\n{actual_content}"
            )

        # Compare linked file outputs
        for expected_linked in test_dir.glob("expected_*.md"):
            # expected_team.md -> team.md
            actual_name = expected_linked.name.replace("expected_", "")
            actual_path = tmpdir / actual_name

            assert actual_path.exists(), f"Expected output file {actual_name} not found"

            actual_content = actual_path.read_text()
            expected_content = expected_linked.read_text()
            assert actual_content == expected_content, (
                f"Output mismatch for {actual_name}:\n"
                f"--- expected ---\n{expected_content}\n"
                f"--- actual ---\n{actual_content}"
            )


# =============================================================================
# Test functions
# =============================================================================


@pytest.mark.parametrize(
    ("name", "test_dir"),
    discover_parse_tests(),
    ids=lambda x: x if isinstance(x, str) else None,
)
def test_parse(name: str, test_dir: Path) -> None:
    """Parse golden tests."""
    run_parse_test(test_dir)


@pytest.mark.parametrize(
    ("name", "test_dir"),
    discover_mutation_tests(),
    ids=lambda x: x if isinstance(x, str) else None,
)
def test_mutation(name: str, test_dir: Path) -> None:
    """Mutation golden tests."""
    run_mutation_test(test_dir)
