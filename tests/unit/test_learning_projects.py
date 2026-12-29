"""Tests for persisted learner project submissions and feedback."""
import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.projects import (
    list_submissions, review_submission, submit_project,
)
from python_toolkit.modules.learning.storage import ProgressStore


def test_project_submission_persists_and_can_be_reviewed(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    created = submit_project(
        store, "cli-task-tracker", "task-tracker-v1",
        "Implemented add/list/complete commands with validation.",
        "file:///home/student/task-tracker",
    )
    assert created.status == "submitted"
    assert list_submissions(store)[0].submission_id == "task-tracker-v1"

    scores = {
        "correctness": 30, "validation": 18, "design": 16,
        "tests": 14, "documentation": 9,
    }
    reviewed, result = review_submission(
        store, "task-tracker-v1", "Good coverage; improve error messages.", scores
    )
    assert reviewed.status == "reviewed"
    assert reviewed.feedback.startswith("Good coverage")
    assert result.awarded_points == sum(scores.values())
    assert list_submissions(store)[0] == reviewed


def test_submission_rejects_duplicate_ids_unknown_projects_and_oversized_text(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    submit_project(store, "cli-task-tracker", "first", "A valid summary.")
    with pytest.raises(ValidationError, match="already exists"):
        submit_project(store, "cli-task-tracker", "first", "Another summary.")
    with pytest.raises(ValidationError, match="Unknown guided project"):
        submit_project(store, "not-a-project", "second", "A valid summary.")
    with pytest.raises(ValidationError, match="summary"):
        submit_project(store, "cli-task-tracker", "third", "x" * 2001)


def test_review_requires_known_submission_and_complete_rubric(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    with pytest.raises(ValidationError, match="Unknown project submission"):
        review_submission(store, "missing", "", {})
    submit_project(store, "cli-task-tracker", "first", "Submission summary.")
    with pytest.raises(ValidationError, match="each criterion exactly once"):
        review_submission(store, "first", "", {"tests": 5})



def test_corrupt_persisted_rubric_is_rejected(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    submit_project(store, "cli-task-tracker", "first", "Submission summary.")
    rows = store.get_settings()["learning-project-submissions"]
    rows[0]["status"] = "reviewed"
    rows[0]["rubric"] = [
        ["correctness", 10],
        ["correctness", 10],
    ]
    store.set_setting("learning-project-submissions", rows)
    with pytest.raises(ValidationError, match="duplicate criteria"):
        list_submissions(store)


def test_corrupt_timestamp_and_out_of_range_persisted_score_are_rejected(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    submit_project(store, "cli-task-tracker", "first", "Submission summary.")
    rows = store.get_settings()["learning-project-submissions"]
    rows[0]["submitted_at"] = "not-a-timestamp"
    store.set_setting("learning-project-submissions", rows)
    with pytest.raises(ValidationError, match="timestamp"):
        list_submissions(store)

    rows[0]["submitted_at"] = "2026-12-29T10:00:00+00:00"
    rows[0]["status"] = "reviewed"
    rows[0]["rubric"] = [
        ["correctness", 36], ["validation", 20], ["design", 20],
        ["tests", 15], ["documentation", 10],
    ]
    store.set_setting("learning-project-submissions", rows)
    with pytest.raises(ValidationError, match="outside its allowed range"):
        list_submissions(store)


def test_submission_rejects_non_string_project_id(tmp_path):
    store = ProgressStore(tmp_path / "progress.sqlite3")
    with pytest.raises(ValidationError, match="Unknown guided project"):
        submit_project(store, ["cli-task-tracker"], "first", "Submission summary.")
