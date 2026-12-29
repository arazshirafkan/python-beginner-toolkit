"""Unit tests for the Python Learning Lab."""
import pytest
from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.learning import (
    LearningProgress, LessonProgress, assess_answers, available_lessons,
    get_lesson, list_lessons, record_attempt,
)

def test_curriculum_has_seventeen_ordered_lessons() -> None:
    lessons = list_lessons()
    assert len(lessons) == 17
    assert lessons[0].id == "basics"
    assert lessons[8].id == "modules"
    assert lessons[-1].id == "packaging"

def test_lesson_lookup_rejects_unknown_id() -> None:
    with pytest.raises(ValidationError, match="Unknown lesson"):
        get_lesson("not-a-lesson")

def test_initial_learning_path_only_exposes_foundations() -> None:
    assert [lesson.id for lesson in available_lessons()] == ["basics"]

def test_prerequisites_unlock_next_lesson() -> None:
    progress = LearningProgress((LessonProgress("basics", 1, 100.0, True),))
    assert "variables" in [lesson.id for lesson in available_lessons(progress)]

def test_assessment_checks_choice_and_exact_answers() -> None:
    result = assess_answers("basics", {"basics-1": "B", "basics-2": " # "})
    assert result.passed
    assert result.score_percent == 100.0

def test_assessment_checks_numeric_answers() -> None:
    result = assess_answers("operators", {"operators-1": 3, "operators-2": "a",
        "operators-3": "8.0"})
    assert result.passed

def test_missing_answers_count_as_incorrect() -> None:
    result = assess_answers("variables", {"variables-1": "b"})
    assert result.correct_count == 1
    assert result.total_count == 3
    assert not result.passed

def test_assessment_rejects_non_object_answers() -> None:
    with pytest.raises(ValidationError, match="JSON object"):
        assess_answers("basics", ["b", "#"])

def test_assessment_rejects_unknown_exercise_ids() -> None:
    with pytest.raises(ValidationError, match="Unknown exercise"):
        assess_answers("basics", {"not-real": "answer"})

def test_assessment_rejects_unsupported_answer_values() -> None:
    with pytest.raises(ValidationError, match="text or a number"):
        assess_answers("basics", {"basics-1": {"nested": "value"}})

def test_assessment_rejects_non_finite_numeric_answers() -> None:
    with pytest.raises(ValidationError, match="finite"):
        assess_answers("operators", {"operators-1": "nan"})

def test_assessment_does_not_execute_submitted_code() -> None:
    result = assess_answers("basics", {"basics-1": "__import__('os').system('echo unsafe')"})
    assert not result.items[0].is_correct

def test_record_attempt_tracks_attempts_best_score_and_completion() -> None:
    first = assess_answers("basics", {"basics-1": "b"})
    second = assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    progress = record_attempt(LearningProgress(), first)
    progress = record_attempt(progress, second)
    assert progress.lessons == (LessonProgress("basics", 2, 100.0, True),)

def test_record_attempt_does_not_mutate_previous_snapshot() -> None:
    result = assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    original = LearningProgress()
    updated = record_attempt(original, result)
    assert original.lessons == ()
    assert updated.lessons[0].completed

def test_record_attempt_preserves_completion_after_later_failure() -> None:
    passed = assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    failed = assess_answers("basics", {})
    progress = record_attempt(record_attempt(LearningProgress(), passed), failed)
    assert progress.lessons[0].completed
    assert progress.lessons[0].best_score_percent == 100.0
    assert progress.lessons[0].attempts == 2



def test_intermediate_and_advanced_lessons_have_prerequisites() -> None:
    lessons = {lesson.id: lesson for lesson in list_lessons()}
    assert lessons["classes"].prerequisites == ("modules",)
    assert lessons["asyncio"].prerequisites == ("comprehensions", "context-managers")
    assert lessons["packaging"].prerequisites == ("testing", "typing")


def test_advanced_lesson_assessment_is_data_only() -> None:
    result = assess_answers(
        "asyncio",
        {
            "asyncio-1": "await",
            "asyncio-2": "b",
            "asyncio-3": "asyncio",
        },
    )
    assert result.passed
    assert result.score_percent == 100.0


def test_learning_path_unlocks_intermediate_content_only_after_prerequisites() -> None:
    progress = LearningProgress(
        (
            LessonProgress("basics", 1, 100.0, True),
            LessonProgress("variables", 1, 100.0, True),
            LessonProgress("strings", 1, 100.0, True),
            LessonProgress("operators", 1, 100.0, True),
            LessonProgress("conditions", 1, 100.0, True),
            LessonProgress("collections", 1, 100.0, True),
            LessonProgress("loops", 1, 100.0, True),
            LessonProgress("functions", 1, 100.0, True),
            LessonProgress("modules", 1, 100.0, True),
        )
    )
    available = {lesson.id for lesson in available_lessons(progress)}
    assert {"classes", "file-io", "comprehensions"} <= available
    assert "asyncio" not in available
