"""Persistence tests for adaptive review cards."""
from datetime import datetime, timezone

from python_toolkit.modules.learning.adaptive import ReviewState, schedule_review
from python_toolkit.modules.learning.storage import ProgressStore


def test_adaptive_review_round_trips_through_local_settings(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    state = schedule_review(
        ReviewState("basics"), 5, now=datetime(2026, 1, 1, tzinfo=timezone.utc)
    )
    store.save_review_state(state)
    assert store.load_review_states() == (state,)
