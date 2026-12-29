"""Public API stability tests for the Learning Lab."""

from python_toolkit.modules import learning


def test_learning_package_exports_documented_public_api() -> None:
    expected = {
        "GuidedProject",
        "ProjectSubmission",
        "submit_project",
        "list_submissions",
        "review_submission",
        "LearningAnalytics",
        "ReviewState",
        "RubricResult",
        "analyze_learning",
        "due_reviews",
        "list_guided_projects",
        "schedule_review",
        "score_project_rubric",
        "select_adaptive_exercises",
        "AssessmentItem",
        "AssessmentResult",
        "Exercise",
        "LearningProgress",
        "Lesson",
        "LessonProgress",
        "LessonSection",
        "ProgressStore",
        "assess_answers",
        "available_lessons",
        "default_database_path",
        "get_lesson",
        "list_lessons",
        "record_attempt",
    }
    assert set(learning.__all__) == expected
    assert all(hasattr(learning, name) for name in expected)


def test_learning_public_api_keeps_safe_assessment_contract() -> None:
    result = learning.assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    assert result.passed
