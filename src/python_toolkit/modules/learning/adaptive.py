"""Deterministic adaptive review, guided projects, rubrics, and learning analytics.

Scheduling is local and data-only. No learner code is executed or uploaded.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.learning import (
    LESSONS, Exercise, LearningProgress, get_lesson,
)

_MAX_INTERVAL_DAYS = 365


@dataclass(frozen=True, slots=True)
class ReviewState:
    lesson_id: str
    repetitions: int = 0
    interval_days: int = 0
    ease_factor: float = 2.5
    due_at: str | None = None
    last_quality: int | None = None


@dataclass(frozen=True, slots=True)
class GuidedProject:
    project_id: str
    title: str
    level: str
    prerequisites: tuple[str, ...]
    brief: str
    deliverables: tuple[str, ...]
    rubric: tuple[tuple[str, int], ...]


@dataclass(frozen=True, slots=True)
class RubricResult:
    project_id: str
    awarded_points: int
    maximum_points: int
    score_percent: float
    passed: bool


@dataclass(frozen=True, slots=True)
class LearningAnalytics:
    total_lessons: int
    completed_lessons: int
    completion_percent: float
    total_attempts: int
    average_best_score: float
    mastered_lessons: tuple[str, ...]
    lessons_to_revisit: tuple[str, ...]


PROJECTS: tuple[GuidedProject, ...] = (
    GuidedProject(
        "cli-task-tracker", "Command-line task tracker", "beginner",
        ("basics", "variables", "conditions", "loops", "functions", "collections"),
        "Design a local task tracker with add, list, complete, and remove operations.",
        ("A runnable CLI entry point", "Input validation and helpful errors",
         "Persistent JSON data with safe writes", "Unit tests for core operations"),
        (
            ("correctness", 35), ("validation", 20), ("design", 20),
            ("tests", 15), ("documentation", 10),
        ),
    ),
    GuidedProject(
        "csv-insights", "CSV insights report", "intermediate",
        ("functions", "collections", "file-io", "comprehensions", "testing"),
        "Build a bounded CSV analysis tool that reports useful summaries "
        "without loading unbounded data.",
        ("Streaming CSV reader", "Numeric summaries and missing-value handling",
         "Clear error reporting", "Tests for malformed and large inputs"),
        (
            ("correctness", 30), ("bounded_io", 25), ("edge_cases", 20),
            ("tests", 15), ("documentation", 10),
        ),
    ),
)


def schedule_review(
    previous: ReviewState, quality: int, *, now: datetime | None = None
) -> ReviewState:
    """Apply a bounded SM-2-style interval update; quality is an explicit 0..5 rating."""
    if previous.lesson_id not in {lesson.id for lesson in LESSONS}:
        raise ValidationError("Review state references an unknown lesson.")
    if type(quality) is not int or not 0 <= quality <= 5:
        raise ValidationError("Review quality must be an integer from 0 to 5.")
    if type(previous.repetitions) is not int or previous.repetitions < 0:
        raise ValidationError("Review repetitions must be a non-negative integer.")
    if (
        type(previous.interval_days) is not int
        or not 0 <= previous.interval_days <= _MAX_INTERVAL_DAYS
    ):
        raise ValidationError("Review interval is outside the supported range.")
    if not 1.3 <= previous.ease_factor <= 3.0:
        raise ValidationError("Review ease factor must be between 1.3 and 3.0.")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValidationError("Review scheduling requires a timezone-aware datetime.")
    current = current.astimezone(timezone.utc)
    if quality < 3:
        repetitions, interval = 0, 1
    else:
        repetitions = previous.repetitions + 1
        if repetitions == 1:
            interval = 1
        elif repetitions == 2:
            interval = 6
        else:
            interval = min(
                _MAX_INTERVAL_DAYS,
                max(1, round(previous.interval_days * previous.ease_factor)),
            )
    delta = 5 - quality
    ease = min(3.0, max(1.3, previous.ease_factor + (0.1 - delta * (0.08 + delta * 0.02))))
    due = current + timedelta(days=interval)
    return ReviewState(previous.lesson_id, repetitions, interval, ease, due.isoformat(), quality)


def due_reviews(
    states: tuple[ReviewState, ...], *, now: datetime | None = None
) -> tuple[ReviewState, ...]:
    """Return due cards in stable due-date order."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValidationError("Review queries require a timezone-aware datetime.")
    due: list[ReviewState] = []
    for state in states:
        if state.lesson_id not in {lesson.id for lesson in LESSONS}:
            raise ValidationError("Review state references an unknown lesson.")
        if state.due_at is None:
            due.append(state)
            continue
        try:
            due_at = datetime.fromisoformat(state.due_at)
        except ValueError as error:
            raise ValidationError("Review due date must be an ISO-8601 timestamp.") from error
        if due_at.tzinfo is None:
            raise ValidationError("Review due date must include a timezone.")
        if due_at <= current:
            due.append(state)
    return tuple(sorted(due, key=lambda item: (item.due_at or "", item.lesson_id)))


def list_guided_projects(progress: LearningProgress | None = None) -> tuple[GuidedProject, ...]:
    completed = {
        item.lesson_id
        for item in (progress or LearningProgress()).lessons
        if item.completed
    }
    return tuple(project for project in PROJECTS if set(project.prerequisites).issubset(completed))


def score_project_rubric(project_id: str, scores: dict[str, int]) -> RubricResult:
    project = next((item for item in PROJECTS if item.project_id == project_id), None)
    if project is None:
        raise ValidationError(f"Unknown guided project '{project_id}'.")
    maximum_by_criterion = dict(project.rubric)
    if set(scores) != set(maximum_by_criterion):
        raise ValidationError("Rubric scores must include each criterion exactly once.")
    for key, value in scores.items():
        if type(value) is not int or not 0 <= value <= maximum_by_criterion[key]:
            raise ValidationError(f"Rubric score for '{key}' is outside its allowed range.")
    awarded = sum(scores.values())
    maximum = sum(maximum_by_criterion.values())
    percent = awarded / maximum * 100
    return RubricResult(project_id, awarded, maximum, percent, percent >= 70)


def analyze_learning(progress: LearningProgress) -> LearningAnalytics:
    known = {lesson.id for lesson in LESSONS}
    rows = {item.lesson_id: item for item in progress.lessons}
    if set(rows) - known:
        raise ValidationError("Learning progress contains an unknown lesson.")
    completed = tuple(sorted(item.lesson_id for item in rows.values() if item.completed))
    attempted = tuple(item for item in rows.values() if item.attempts > 0)
    average = (
        sum(item.best_score_percent for item in attempted) / len(attempted)
        if attempted else 0.0
    )
    revisit = tuple(sorted(
        item.lesson_id for item in attempted
        if not item.completed or item.best_score_percent < 80
    ))
    total_attempts = sum(item.attempts for item in rows.values())
    count = len(completed)
    return LearningAnalytics(
        len(LESSONS), count, count / len(LESSONS) * 100,
        total_attempts, average, completed, revisit,
    )


def select_adaptive_exercises(
    lesson_id: str,
    correct_counts: dict[str, int],
    attempt_counts: dict[str, int],
    *,
    limit: int = 3,
) -> tuple[Exercise, ...]:
    """Prioritize exercises with the weakest observed accuracy, deterministically."""
    lesson = get_lesson(lesson_id)
    exercise_ids = {exercise.id for exercise in lesson.exercises}
    if set(correct_counts) - exercise_ids or set(attempt_counts) - exercise_ids:
        raise ValidationError("Adaptive performance contains an unknown exercise ID.")
    if type(limit) is not int or not 1 <= limit <= len(lesson.exercises):
        raise ValidationError("Adaptive exercise limit is outside the lesson's exercise count.")
    ranking: list[tuple[float, int, str, Exercise]] = []
    for exercise in lesson.exercises:
        attempts = attempt_counts.get(exercise.id, 0)
        correct = correct_counts.get(exercise.id, 0)
        if (
            type(attempts) is not int or not 0 <= attempts <= 1_000_000
            or type(correct) is not int or not 0 <= correct <= attempts
        ):
            raise ValidationError("Adaptive exercise counts must be bounded and consistent.")
        accuracy = correct / attempts if attempts else 0.0
        ranking.append((accuracy, -attempts, exercise.id, exercise))
    ranking.sort(key=lambda item: (item[0], item[1], item[2]))
    return tuple(item[3] for item in ranking[:limit])
