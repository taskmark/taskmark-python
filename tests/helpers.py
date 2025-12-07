"""Shared test utilities."""

from pathlib import Path
from typing import Any

import pytest
import yaml


DATA_DIR = Path(__file__).parent / "data"


def load_cases(filename: str) -> list[tuple[str, str, dict]]:
    """Load test cases from a markdown file in tests/data/.

    File format:
        ---
        [input markdown]
        ===
        [expected YAML]
        ---

    Returns:
        List of (test_id, input_md, expected_dict) tuples.
        Test IDs are filename:line_number where the block starts.
    """
    filepath = DATA_DIR / filename
    content = filepath.read_text()
    lines = content.split("\n")

    cases = []
    current_block: list[str] = []
    block_start_line = 1

    for i, line in enumerate(lines, start=1):
        if line == "---":
            if current_block:
                case = _parse_block(current_block, block_start_line, filename)
                if case:
                    cases.append(case)
            current_block = []
            block_start_line = i + 1
        else:
            current_block.append(line)

    # Handle last block if no trailing ---
    if current_block:
        case = _parse_block(current_block, block_start_line, filename)
        if case:
            cases.append(case)

    return cases


def _parse_block(
    lines: list[str], start_line: int, filename: str
) -> tuple[str, str, dict] | None:
    """Parse a single test block into (id, input, expected)."""
    block_text = "\n".join(lines).strip()
    if "===" not in block_text:
        return None

    input_md, expected_yaml = block_text.split("===", 1)
    input_md = input_md.strip()
    expected_yaml = expected_yaml.strip()

    try:
        expected = yaml.safe_load(expected_yaml)
        # Normalize: wrap single task in tasks list
        if "tasks" not in expected:
            expected = {"tasks": [expected]}
        return (f"{filename}:{start_line}", input_md, expected)
    except yaml.YAMLError as e:
        pytest.fail(f"Invalid YAML in {filename} at line {start_line}: {e}")
        return None


def match_task(actual: dict, expected: dict, path: str = "") -> list[str]:
    """Compare actual task dict against expected, returning mismatches.

    Supports recursive matching of subtasks and notes.
    Normalizes before comparison:
    - Tags are sorted alphabetically
    - Numeric priority strings are converted to integers
    """
    errors = []

    for key, exp_val in expected.items():
        if key not in actual:
            errors.append(f"{path}{key}: missing in actual")
            continue

        act_val = actual[key]

        # Normalize tags: sort both before comparing
        if key in ("tags", "explicit_tags", "inherited_tags") and isinstance(exp_val, list):
            exp_val = sorted(exp_val)
            act_val = sorted(act_val) if isinstance(act_val, list) else act_val

        # Normalize priority: convert string to int if numeric
        if key == "priority":
            if isinstance(act_val, str) and act_val.isdigit():
                act_val = int(act_val)
            if isinstance(exp_val, str) and exp_val.isdigit():
                exp_val = int(exp_val)

        if key == "subtasks" and isinstance(exp_val, list):
            errors.extend(_match_list(act_val, exp_val, f"{path}subtasks", match_task))
        elif key == "notes" and isinstance(exp_val, list):
            errors.extend(_match_notes(act_val, exp_val, f"{path}notes"))
        elif isinstance(exp_val, (list, dict)):
            if act_val != exp_val:
                errors.append(f"{path}{key}: expected {exp_val}, got {act_val}")
        elif act_val != exp_val:
            errors.append(f"{path}{key}: expected {exp_val!r}, got {act_val!r}")

    return errors


def _match_list(
    actual: list, expected: list, path: str, matcher: callable
) -> list[str]:
    """Match two lists element-wise using a matcher function."""
    errors = []
    if len(actual) != len(expected):
        errors.append(f"{path}: expected {len(expected)} items, got {len(actual)}")
    else:
        for i, (act, exp) in enumerate(zip(actual, expected)):
            errors.extend(matcher(act, exp, f"{path}[{i}]."))
    return errors


def _match_notes(actual: list, expected: list, path: str) -> list[str]:
    """Match notes, handling both string and dict formats."""
    errors = []
    if len(actual) != len(expected):
        errors.append(f"{path}: expected {len(expected)} items, got {len(actual)}")
        return errors

    for i, (act_note, exp_note) in enumerate(zip(actual, expected)):
        # Normalize actual note
        act_text = act_note.text if hasattr(act_note, "text") else act_note.get("text")
        act_repeat = (
            act_note.has_repeat_tag
            if hasattr(act_note, "has_repeat_tag")
            else act_note.get("has_repeat_tag")
        )

        if isinstance(exp_note, str):
            if act_text != exp_note:
                errors.append(f"{path}[{i}]: expected {exp_note!r}, got {act_text!r}")
        elif isinstance(exp_note, dict):
            if "text" in exp_note and act_text != exp_note["text"]:
                errors.append(
                    f"{path}[{i}].text: expected {exp_note['text']!r}, got {act_text!r}"
                )
            if "has_repeat_tag" in exp_note and act_repeat != exp_note["has_repeat_tag"]:
                errors.append(
                    f"{path}[{i}].has_repeat_tag: expected {exp_note['has_repeat_tag']!r}, got {act_repeat!r}"
                )

    return errors


def subset_match(expected: Any, actual: Any, path: str = "") -> list[str]:
    """Check that all fields in expected exist and match in actual.

    Unlike match_task, this allows actual to have extra fields.
    Used for golden tests where we only check specified fields.
    """
    errors = []

    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return [f"{path}: expected dict, got {type(actual).__name__}"]
        for key, exp_val in expected.items():
            if key not in actual:
                errors.append(f"{path}.{key}: missing in actual")
            else:
                errors.extend(subset_match(exp_val, actual[key], f"{path}.{key}"))

    elif isinstance(expected, list):
        if not isinstance(actual, list):
            return [f"{path}: expected list, got {type(actual).__name__}"]
        if len(expected) != len(actual):
            return [f"{path}: expected {len(expected)} items, got {len(actual)}"]
        for i, (exp_item, act_item) in enumerate(zip(expected, actual, strict=True)):
            errors.extend(subset_match(exp_item, act_item, f"{path}[{i}]"))

    elif expected != actual:
        errors.append(f"{path}: expected {expected!r}, got {actual!r}")

    return errors
