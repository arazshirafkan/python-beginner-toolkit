"""Tests for adaptive review and learning project analytics."""
from datetime import datetime, timezone

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.adaptive import (
    ReviewState, analyze_learning, due_reviews, list_guided_projects,
    schedule_review, score_project_rubric,
)
from python_toolkit.modules.learning.learning import LearningProgress, LessonProgress, LESSONS


def test_review_intervals_and_lapse_reset_are_deterministic():
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    first = schedule_review(ReviewState("basics"), 5, now=now)
    assert first.interval_days == 1 and first.repetitions == 1
    second = schedule_review(first, 4, now=now)
    assert second.interval_days == 6 and second.repetitions == 2
    lapse = schedule_review(second, 2, now=now)
    assert lapse.interval_days == 1 and lapse.repetitions == 0


def test_due_reviews_reject_naive_clock_and_sort():
    now = datetime(2026, 1, 2, tzinfo=timezone.utc)
    later = schedule_review(ReviewState("basics"), 5, now=now)
    assert due_reviews((later,), now=now) == ()
    with pytest.raises(ValidationError, match="timezone-aware"):
        due_reviews((), now=datetime(2026, 1, 1))


def test_guided_projects_unlock_from_prerequisites():
    assert list_guided_projects() == ()
    completed = LearningProgress(tuple(
        LessonProgress(item.id, 1, 100, True)
        for item in LESSONS
        if item.id in {"basics", "variables", "conditions", "loops", "functions", "collections"}
    ))
    assert list_guided_projects(completed)[0].project_id == "cli-task-tracker"


def test_rubric_requires_exact_bounded_criteria():
    project = list_guided_projects(LearningProgress(tuple(
        LessonProgress(item.id, 1, 100, True) for item in LESSONS
        if item.id in {"basics", "variables", "conditions", "loops", "functions", "collections"}
    )))[0]
    scores = {key: maximum for key, maximum in project.rubric}
    result = score_project_rubric(project.project_id, scores)
    assert result.passed and result.score_percent == 100
    with pytest.raises(ValidationError):
        score_project_rubric(project.project_id, {"correctness": 100})


def test_analytics_counts_completion_attempts_and_revisit():
    progress = LearningProgress((LessonProgress("basics", 2, 75, False),))
    report = analyze_learning(progress)
    assert report.total_lessons == len(LESSONS)
    assert report.total_attempts == 2
    assert report.lessons_to_revisit == ("basics",)
