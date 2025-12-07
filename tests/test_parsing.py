"""Tests for task line parsing - tokenization and structure.

Test cases are defined in markdown files as blocks separated by ---
Each block has input markdown, then ===, then expected YAML output.
"""

from pathlib import Path

import pytest
import yaml

from taskmark import parse_string


# ─────────────────────────────────────────────────────────────────────────────
# Load test cases from markdown file
# ─────────────────────────────────────────────────────────────────────────────


def load_cases_from_file(filepath: Path) -> list[tuple[str, str, dict]]:
    """Load test cases from a markdown file.

    Returns list of (test_id, input_md, expected_dict) tuples.
    Test IDs are line numbers where the block starts.
    """
    content = filepath.read_text()
    lines = content.split("\n")

    cases = []
    current_block: list[str] = []
    block_start_line = 1

    for i, line in enumerate(lines, start=1):
        if line == "---":
            if current_block:
                block_text = "\n".join(current_block).strip()
                if "===" in block_text:
                    input_md, expected_yaml = block_text.split("===", 1)
                    input_md = input_md.strip()
                    expected_yaml = expected_yaml.strip()

                    try:
                        expected = yaml.safe_load(expected_yaml)
                        # If no 'tasks' key, wrap as single task
                        if "tasks" not in expected:
                            expected = {"tasks": [expected]}
                        cases.append((f"L{block_start_line}", input_md, expected))
                    except yaml.YAMLError as e:
                        pytest.fail(f"Invalid YAML at line {block_start_line}: {e}")

            current_block = []
            block_start_line = i + 1
        else:
            current_block.append(line)

    # Handle last block if no trailing ---
    if current_block:
        block_text = "\n".join(current_block).strip()
        if "===" in block_text:
            input_md, expected_yaml = block_text.split("===", 1)
            input_md = input_md.strip()
            expected_yaml = expected_yaml.strip()

            try:
                expected = yaml.safe_load(expected_yaml)
                # If no 'tasks' key, wrap as single task
                if "tasks" not in expected:
                    expected = {"tasks": [expected]}
                cases.append((f"L{block_start_line}", input_md, expected))
            except yaml.YAMLError as e:
                pytest.fail(f"Invalid YAML at line {block_start_line}: {e}")

    return cases


def _match_task(actual: dict, expected: dict, path: str = "") -> list[str]:
    """Compare actual task dict against expected, returning list of mismatches."""
    errors = []

    for key, exp_val in expected.items():
        if key not in actual:
            errors.append(f"{path}{key}: missing in actual")
            continue

        act_val = actual[key]

        if key == "subtasks" and isinstance(exp_val, list):
            if len(act_val) != len(exp_val):
                errors.append(f"{path}subtasks: expected {len(exp_val)} items, got {len(act_val)}")
            else:
                for i, (act_sub, exp_sub) in enumerate(zip(act_val, exp_val)):
                    errors.extend(_match_task(act_sub, exp_sub, f"{path}subtasks[{i}]."))
        elif key == "notes" and isinstance(exp_val, list):
            if len(act_val) != len(exp_val):
                errors.append(f"{path}notes: expected {len(exp_val)} items, got {len(act_val)}")
            else:
                for i, (act_note, exp_note) in enumerate(zip(act_val, exp_val)):
                    # Handle Note objects or dicts
                    act_text = act_note.text if hasattr(act_note, "text") else act_note.get("text")
                    act_repeat = act_note.has_repeat_tag if hasattr(act_note, "has_repeat_tag") else act_note.get("has_repeat_tag")

                    if isinstance(exp_note, str):
                        if act_text != exp_note:
                            errors.append(f"{path}notes[{i}]: expected '{exp_note}', got '{act_text}'")
                    elif isinstance(exp_note, dict):
                        if "text" in exp_note and act_text != exp_note["text"]:
                            errors.append(f"{path}notes[{i}].text: expected {exp_note['text']!r}, got {act_text!r}")
                        if "has_repeat_tag" in exp_note and act_repeat != exp_note["has_repeat_tag"]:
                            errors.append(f"{path}notes[{i}].has_repeat_tag: expected {exp_note['has_repeat_tag']!r}, got {act_repeat!r}")
        elif isinstance(exp_val, list):
            if act_val != exp_val:
                errors.append(f"{path}{key}: expected {exp_val}, got {act_val}")
        elif isinstance(exp_val, dict):
            if act_val != exp_val:
                errors.append(f"{path}{key}: expected {exp_val}, got {act_val}")
        elif act_val != exp_val:
            errors.append(f"{path}{key}: expected {exp_val!r}, got {act_val!r}")

    return errors


def run_parsing_test(input_md: str, expected: dict) -> None:
    """Run a parsing test against expected output."""
    store = parse_string(input_md + "\n")

    # Check task count
    expected_tasks = expected.get("tasks", [])
    if len(store.tasks) != len(expected_tasks):
        pytest.fail(f"Expected {len(expected_tasks)} tasks, got {len(store.tasks)}")

    # Check each task
    errors = []
    for i, (task, exp_task) in enumerate(zip(store.tasks, expected_tasks)):
        task_dict = task.to_dict(exclude_empty=False, include_provenance=True)
        errors.extend(_match_task(task_dict, exp_task, f"tasks[{i}]."))

    if errors:
        pytest.fail("Parse mismatch:\n  " + "\n  ".join(errors))


# ─────────────────────────────────────────────────────────────────────────────
# Parametrized tests
# ─────────────────────────────────────────────────────────────────────────────

TESTS_DIR = Path(__file__).parent

BASIC_CASES = load_cases_from_file(TESTS_DIR / "parsing_cases.md")
SUBTASK_CASES = load_cases_from_file(TESTS_DIR / "parsing_subtasks.md")
INHERITANCE_CASES = load_cases_from_file(TESTS_DIR / "parsing_inheritance.md")


@pytest.mark.parametrize(
    "input_md,expected",
    [(c[1], c[2]) for c in BASIC_CASES],
    ids=[c[0] for c in BASIC_CASES],
)
def test_parsing(input_md: str, expected: dict) -> None:
    """Test basic task line parsing."""
    run_parsing_test(input_md, expected)


@pytest.mark.parametrize(
    "input_md,expected",
    [(c[1], c[2]) for c in SUBTASK_CASES],
    ids=[c[0] for c in SUBTASK_CASES],
)
def test_subtasks(input_md: str, expected: dict) -> None:
    """Test subtask and note parsing."""
    run_parsing_test(input_md, expected)


@pytest.mark.parametrize(
    "input_md,expected",
    [(c[1], c[2]) for c in INHERITANCE_CASES],
    ids=[c[0] for c in INHERITANCE_CASES],
)
def test_inheritance(input_md: str, expected: dict) -> None:
    """Test heading inheritance (projects, tags, assignees)."""
    run_parsing_test(input_md, expected)
