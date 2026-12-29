"""Persistence tests for adaptive review cards."""
from datetime import UTC, datetime

from python_toolkit.modules.learning.adaptive import ReviewState, schedule_review
from python_toolkit.modules.learning.storage import ProgressStore


def test_adaptive_review_round_trips_through_local_settings(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    state = schedule_review(
        ReviewState("basics"), 5, now=datetime(2026, 1, 1, tzinfo=UTC)
    )
    store.save_review_state(state)
    assert store.load_review_states() == (state,)



def test_per_exercise_performance_persists_and_can_drive_adaptive_selection(tmp_path):
    from python_toolkit.modules.learning.adaptive import select_adaptive_exercises
    from python_toolkit.modules.learning.learning import AssessmentItem, AssessmentResult

    store = ProgressStore(tmp_path / "progress.sqlite3")
    result = AssessmentResult(
        "basics",
        (
            AssessmentItem("basics-1", True, "Correct."),
            AssessmentItem("basics-2", False, "Try again."),
        ),
        1,
        2,
        50.0,
        False,
    )
    store.record_assessment(result)
    correct, attempts = store.load_exercise_performance("basics")
    assert correct == {"basics-1": 1, "basics-2": 0}
    assert attempts == {"basics-1": 1, "basics-2": 1}

    chosen = select_adaptive_exercises("basics", correct, attempts, limit=1)
    assert chosen[0].id == "basics-2"


def test_per_exercise_performance_accumulates_and_rejects_incomplete_results(tmp_path):
    import pytest

    from python_toolkit.core.errors import ValidationError
    from python_toolkit.modules.learning.learning import AssessmentItem, AssessmentResult

    store = ProgressStore(tmp_path / "progress.sqlite3")
    first = AssessmentResult(
        "basics",
        (
            AssessmentItem("basics-1", True, "Correct."),
            AssessmentItem("basics-2", False, "Try again."),
        ),
        1, 2, 50.0, False,
    )
    second = AssessmentResult(
        "basics",
        (
            AssessmentItem("basics-1", True, "Correct."),
            AssessmentItem("basics-2", True, "Correct."),
        ),
        2, 2, 100.0, True,
    )
    store.record_assessment(first)
    store.record_assessment(second)
    correct, attempts = store.load_exercise_performance("basics")
    assert correct == {"basics-1": 2, "basics-2": 1}
    assert attempts == {"basics-1": 2, "basics-2": 2}

    incomplete = AssessmentResult(
        "basics", (AssessmentItem("basics-1", True, "Correct."),),
        1, 1, 100.0, True,
    )
    with pytest.raises(ValidationError, match="incomplete or invalid"):
        store.record_assessment(incomplete)
