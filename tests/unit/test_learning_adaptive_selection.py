"""Tests for mastery-weighted adaptive exercise selection."""
import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.adaptive import select_adaptive_exercises


def test_adaptive_selector_prioritizes_weakest_exercises_deterministically():
    selected = select_adaptive_exercises(
        "basics",
        {"basics-1": 4, "basics-2": 1},
        {"basics-1": 5, "basics-2": 5},
        limit=2,
    )
    assert [item.id for item in selected] == ["basics-2", "basics-1"]


def test_adaptive_selector_rejects_inconsistent_or_unknown_performance():
    with pytest.raises(ValidationError, match="consistent"):
        select_adaptive_exercises("basics", {"basics-1": 2}, {"basics-1": 1})
    with pytest.raises(ValidationError, match="unknown"):
        select_adaptive_exercises("basics", {"missing": 0}, {"missing": 0})
