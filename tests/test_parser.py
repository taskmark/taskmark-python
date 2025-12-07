"""Tests for _parser.py - grammar tokenization.

Tests the Lark grammar (grammar.lark) via parse_string().
Covers: states, list markers, priorities, projects, tags,
assignees, estimates, dates, recurrence, custom fields, escaping.
"""

import pytest

from helpers import load_cases, match_task
from taskmark import loads


CASES = load_cases("parser.md")


@pytest.mark.parametrize(
    "input_md,expected",
    [(c[1], c[2]) for c in CASES],
    ids=[c[0] for c in CASES],
)
def test_parser(input_md: str, expected: dict) -> None:
    """Test grammar tokenization."""
    store = loads(input_md + "\n")

    expected_tasks = expected.get("tasks", [])
    assert len(store.tasks) == len(expected_tasks), (
        f"Expected {len(expected_tasks)} tasks, got {len(store.tasks)}"
    )

    errors = []
    for i, (task, exp_task) in enumerate(zip(store.tasks, expected_tasks)):
        task_dict = task.to_dict(exclude_empty=False, include_provenance=True)
        errors.extend(match_task(task_dict, exp_task, f"tasks[{i}]."))

    if errors:
        pytest.fail("Parse mismatch:\n  " + "\n  ".join(errors))
