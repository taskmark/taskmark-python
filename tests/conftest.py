"""Shared test configuration."""

import sys
from pathlib import Path

import pytest

# Add src to path for editable install compatibility
src_path = Path(__file__).parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))


@pytest.fixture
def sample_markdown() -> str:
    """Provide sample markdown content for testing."""
    return """# TODO +work

- [ ] Sample task #urgent
- [x] Completed task
"""
