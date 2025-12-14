"""Spec golden file tests for taskmark.

Runs the official TaskMark spec tests from tests/data/spec/.

Test Structure (spec format):
    T{NN}_{name}/
        input.md            # Root file to parse
        input_{linked}.md   # Linked files (copied as {linked}.md)
        parsed.yaml         # Expected parse output (subset matching)
        mutation.yaml       # Mutations to apply (optional)
        mutated.md          # Expected output after mutation
        mutated_{linked}.md # Expected linked file outputs
"""

import shutil
import tempfile
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

import taskmark
from helpers import subset_match

# Spec tests location (symlink to externals/taskmark-spec/tests)
SPEC_TESTS_DIR = Path(__file__).parent / "data" / "spec"


def discover_spec_tests() -> list[tuple[str, Path]]:
    """Discover all spec tests from T{NN}_* directories."""
    tests = []
    if not SPEC_TESTS_DIR.exists():
        return tests

    for test_dir in sorted(SPEC_TESTS_DIR.iterdir()):
        # Skip non-directories and duplicates (e.g., "T11_locales 2")
        if not test_dir.is_dir():
            continue
        if not test_dir.name.startswith("T") or " " in test_dir.name:
            continue

        # Must have input.md and parsed.yaml
        input_md = test_dir / "input.md"
        parsed_yaml = test_dir / "parsed.yaml"

        if input_md.exists() and parsed_yaml.exists():
            tests.append((test_dir.name, test_dir))

    return tests


def note_to_dict(note: dict[str, Any]) -> dict[str, Any]:
    """Convert a Note dict (from asdict) to comparison format."""
    result = {}
    for k, v in note.items():
        if v is None:
            continue
        # Convert file Path to filename string
        if k == "file" and isinstance(v, Path):
            v = v.name
        result[k] = v
    return result


def task_to_dict(task: Any) -> dict[str, Any]:
    """Convert Task dataclass to dict for comparison.

    Also normalizes field names to match spec format:
    - file: convert Path to filename string
    - notes: convert Note dicts, normalizing file paths
    - tags/explicit_tags: sorted alphabetically per spec
    """
    if is_dataclass(task) and not isinstance(task, type):
        d = asdict(task)
        result = {}

        for k, v in d.items():
            if v is None:
                continue
            if isinstance(v, list) and len(v) == 0:
                continue
            if isinstance(v, dict) and len(v) == 0:
                continue

            # Convert file Path to filename string
            if k == "file" and isinstance(v, Path):
                v = v.name

            # Sort tags alphabetically per spec
            if k in ("tags", "explicit_tags", "inherited_tags") and isinstance(v, list):
                v = sorted(v)

            # Handle nested dataclasses
            if k == "subtasks" and v:
                result[k] = [task_to_dict(s) for s in task.subtasks]
            elif k == "notes" and v:
                result[k] = [note_to_dict(n) for n in v]
            else:
                result[k] = v
        return result
    elif isinstance(task, dict):
        return task
    else:
        raise TypeError(f"Expected Task or dict, got {type(task)}")


def normalize_content(content: str) -> str:
    """Normalize file content for comparison.

    - Normalize line endings (CRLF -> LF)
    - Remove trailing whitespace from lines
    - Remove trailing empty lines
    """
    content = content.replace("\r\n", "\n")
    lines = [line.rstrip() for line in content.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def setup_temp_dir(test_dir: Path, tmpdir: Path) -> None:
    """Copy test files to temp directory with proper naming.

    - input.md -> input.md (unchanged)
    - input_{name}.md -> {name}.md (strip prefix)
    - {name}.md -> {name}.md (direct copy for non-prefixed linked files)
    """
    # Copy input.md
    shutil.copy(test_dir / "input.md", tmpdir / "input.md")

    # Copy input_*.md files, stripping prefix
    for input_file in test_dir.glob("input_*.md"):
        # input_backend.md -> backend.md
        dest_name = input_file.name.replace("input_", "", 1)
        shutil.copy(input_file, tmpdir / dest_name)

    # Also copy non-prefixed .md files (linked files without input_ prefix)
    for md_file in test_dir.glob("*.md"):
        # Skip input.md, mutated*.md, input_*.md (already handled)
        if md_file.name.startswith("input") or md_file.name.startswith("mutated"):
            continue
        # Copy directly (e.g., backend.md -> backend.md)
        shutil.copy(md_file, tmpdir / md_file.name)


def run_spec_test(test_dir: Path) -> None:
    """Run a spec golden test.

    Phases:
    1. Setup: Copy files to temp directory
    2. Parse: Load and parse files
    3. Verify Parse: Compare against parsed.yaml (subset matching)
    4. Mutate: Apply mutations if mutation.yaml exists
    5. Serialize: Write changes to disk
    6. Verify Output: Compare against mutated.md and mutated_*.md
    """
    parsed_yaml = test_dir / "parsed.yaml"
    mutation_yaml = test_dir / "mutation.yaml"
    mutated_md = test_dir / "mutated.md"

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Phase 1: Setup
        setup_temp_dir(test_dir, tmpdir)

        # Phase 2: Parse
        store = taskmark.load(tmpdir / "input.md")

        # Phase 3: Verify Parse
        with parsed_yaml.open() as f:
            expected = yaml.safe_load(f)

        # Convert tasks to dicts for comparison
        actual_tasks = [task_to_dict(t) for t in store.tasks]

        # Subset matching for tasks
        if "tasks" in expected:
            errors = subset_match(expected["tasks"], actual_tasks, "tasks")
            assert not errors, f"Parse mismatch:\n" + "\n".join(errors)

        # Check warnings if specified
        if "warnings" in expected:
            actual_warnings = []
            for w in store.warnings:
                wd = {"line": w.line, "message": w.message}
                if w.source_file:
                    # Convert to filename only for comparison
                    wd["source_file"] = Path(w.source_file).name
                actual_warnings.append(wd)

            # Normalize expected warnings to check only line
            # (message may have absolute path differences)
            expected_warnings = expected["warnings"]
            for ew in expected_warnings:
                # Skip message check if it contains a path that might differ
                pass  # Keep as-is, rely on subset_match

            errors = subset_match(expected_warnings, actual_warnings, "warnings")
            assert not errors, f"Warnings mismatch:\n" + "\n".join(errors)

        # Phase 4 & 5: Mutate and Serialize (if mutation.yaml exists)
        if mutation_yaml.exists():
            with mutation_yaml.open() as f:
                spec = yaml.safe_load(f)

            options = spec.get("options", {})

            # Support both single mutation and batch mutations format
            if "mutations" in spec:
                mutations = spec["mutations"]
            elif "target" in spec:
                # Single mutation format: wrap in list
                mutations = [{
                    "target": spec.get("target", {}),
                    "changes": spec.get("changes", {}),
                    "expected_result": spec.get("expected_result"),
                }]
            else:
                mutations = []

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

                # Call update with optional fixed date and file
                result = taskmark.update(
                    store,
                    title=target.get("title"),
                    project=target.get("project"),
                    changes=changes,
                    today=options.get("today"),
                    file=target.get("file"),
                )

                # Check expected result if specified
                expected_result = mutation.get("expected_result")
                if expected_result:
                    expected_status = expected_result.get("status", "success")
                    assert result.status.value == expected_status, (
                        f"Mutation {i + 1}: Expected status {expected_status}, "
                        f"got {result.status.value}"
                    )

            # Write changes to disk
            taskmark.write_updates(store)

            # Phase 6: Verify Output
            if mutated_md.exists():
                actual_content = normalize_content((tmpdir / "input.md").read_text())
                expected_content = normalize_content(mutated_md.read_text())
                assert actual_content == expected_content, (
                    f"Output mismatch for input.md:\n"
                    f"--- expected ---\n{expected_content}\n"
                    f"--- actual ---\n{actual_content}"
                )

            # Check linked file outputs - support both naming conventions:
            # - mutated_{name}.md (prefix style, e.g., mutated_backend.md)
            # - {name}_mutated.md (suffix style, e.g., backend_mutated.md)
            for expected_linked in test_dir.glob("mutated_*.md"):
                # mutated_backend.md -> backend.md
                actual_name = expected_linked.name.replace("mutated_", "", 1)
                actual_path = tmpdir / actual_name

                assert actual_path.exists(), f"Expected output file {actual_name} not found"

                actual_content = normalize_content(actual_path.read_text())
                expected_content = normalize_content(expected_linked.read_text())
                assert actual_content == expected_content, (
                    f"Output mismatch for {actual_name}:\n"
                    f"--- expected ---\n{expected_content}\n"
                    f"--- actual ---\n{actual_content}"
                )

            for expected_linked in test_dir.glob("*_mutated.md"):
                # backend_mutated.md -> backend.md
                actual_name = expected_linked.name.replace("_mutated.md", ".md")
                actual_path = tmpdir / actual_name

                assert actual_path.exists(), f"Expected output file {actual_name} not found"

                actual_content = normalize_content(actual_path.read_text())
                expected_content = normalize_content(expected_linked.read_text())
                assert actual_content == expected_content, (
                    f"Output mismatch for {actual_name}:\n"
                    f"--- expected ---\n{expected_content}\n"
                    f"--- actual ---\n{actual_content}"
                )


@pytest.mark.parametrize(
    ("name", "test_dir"),
    discover_spec_tests(),
    ids=lambda x: x if isinstance(x, str) else None,
)
def test_golden(name: str, test_dir: Path) -> None:
    """Spec golden tests."""
    run_spec_test(test_dir)
