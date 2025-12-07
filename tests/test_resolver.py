"""Tests for _resolver.py - inheritance resolution.

Tests context inheritance from markdown headings.
Covers: project paths, tags, assignees, nested headings.
"""

import pytest

from helpers import load_cases, match_task
from taskmark import loads


CASES = load_cases("resolver.md")


@pytest.mark.parametrize(
    "input_md,expected",
    [(c[1], c[2]) for c in CASES],
    ids=[c[0] for c in CASES],
)
def test_resolver(input_md: str, expected: dict) -> None:
    """Test heading inheritance resolution."""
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
