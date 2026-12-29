"""Local, bounded project submission and mentor-feedback workflow.

Only metadata and learner-authored reflections are stored. Project source files are
never executed, uploaded, or modified by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import re
from typing import Any

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.adaptive import PROJECTS, RubricResult, score_project_rubric
from python_toolkit.modules.learning.storage import ProgressStore

_STORAGE_KEY = "learning-project-submissions"
_MAX_SUBMISSIONS = 100
_MAX_TEXT = 2_000
_MAX_REFERENCE = 500
_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


@dataclass(frozen=True, slots=True)
class ProjectSubmission:
    submission_id: str
    project_id: str
    summary: str
    artifact_reference: str
    submitted_at: str
    status: str = "submitted"
    feedback: str = ""
    rubric: tuple[tuple[str, int], ...] = ()


def _text(value: str, field: str, maximum: int, *, required: bool = True) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be text.")
    normalized = value.strip()
    if (required and not normalized) or len(normalized) > maximum:
        raise ValidationError(f"{field} must contain 1-{maximum} characters.")
    if any(ord(character) < 32 and character not in "\n\t" for character in normalized):
        raise ValidationError(f"{field} contains unsupported control characters.")
    return normalized


def _decode(value: Any) -> list[dict[str, Any]]:
    if value is None:
        return []
    if not isinstance(value, list) or len(value) > _MAX_SUBMISSIONS:
        raise ValidationError("Stored project submissions are invalid or exceed the limit.")
    seen: set[str] = set()
    allowed = {"submission_id", "project_id", "summary", "artifact_reference",
               "submitted_at", "status", "feedback", "rubric"}
    for row in value:
        if not isinstance(row, dict) or set(row) != allowed:
            raise ValidationError("Stored project submission has an invalid schema.")
        sid = row["submission_id"]
        if not isinstance(sid, str) or not _ID.fullmatch(sid) or sid in seen:
            raise ValidationError("Stored project submission ID is invalid or duplicated.")
        seen.add(sid)
        project_id = row["project_id"]
        if not isinstance(project_id, str) or project_id not in {
            project.project_id for project in PROJECTS
        }:
            raise ValidationError("Stored project submission references an unknown project.")
        _text(row["summary"], "Stored summary", _MAX_TEXT)
        _text(
            row["artifact_reference"], "Stored artifact reference",
            _MAX_REFERENCE, required=False,
        )
        _text(row["feedback"], "Stored feedback", _MAX_TEXT, required=False)
        if not isinstance(row["status"], str) or row["status"] not in {
            "submitted", "reviewed"
        }:
            raise ValidationError("Stored project submission status is invalid.")
        timestamp = row["submitted_at"]
        if not isinstance(timestamp, str) or len(timestamp) > 40:
            raise ValidationError("Stored project submission timestamp is invalid.")
        try:
            parsed_timestamp = datetime.fromisoformat(timestamp)
        except ValueError as error:
            raise ValidationError("Stored project submission timestamp is invalid.") from error
        if parsed_timestamp.tzinfo is None:
            raise ValidationError("Stored project submission timestamp must include a timezone.")
        rubric = row["rubric"]
        if not isinstance(rubric, list) or any(
            not isinstance(item, list) or len(item) != 2
            or not isinstance(item[0], str) or type(item[1]) is not int
            for item in rubric
        ):
            raise ValidationError("Stored project rubric is invalid.")
        criteria = [item[0] for item in rubric]
        if len(criteria) != len(set(criteria)):
            raise ValidationError("Stored project rubric contains duplicate criteria.")
        if row["status"] == "submitted" and (rubric or row["feedback"]):
            raise ValidationError("Unreviewed project submission contains review data.")
        if row["status"] == "reviewed":
            if not rubric:
                raise ValidationError("Reviewed project submission is missing rubric scores.")
            score_project_rubric(project_id, dict(rubric))
    return value


def list_submissions(store: ProgressStore) -> tuple[ProjectSubmission, ...]:
    """Return validated local submissions in reverse chronological order."""
    rows = _decode(store.get_settings().get(_STORAGE_KEY))
    return tuple(
        ProjectSubmission(
            row["submission_id"], row["project_id"], row["summary"],
            row["artifact_reference"], row["submitted_at"], row["status"],
            row["feedback"], tuple((item[0], item[1]) for item in row["rubric"]),
        )
        for row in reversed(rows)
    )


def submit_project(
    store: ProgressStore, project_id: str, submission_id: str,
    summary: str, artifact_reference: str = "",
) -> ProjectSubmission:
    """Save a learner's project summary and optional local path/URL reference."""
    if not isinstance(project_id, str) or project_id not in {
        project.project_id for project in PROJECTS
    }:
        raise ValidationError(f"Unknown guided project '{project_id}'.")
    if not isinstance(submission_id, str) or not _ID.fullmatch(submission_id):
        raise ValidationError("Submission ID must be a lowercase slug of up to 64 characters.")
    summary = _text(summary, "Project summary", _MAX_TEXT)
    artifact_reference = _text(
        artifact_reference, "Artifact reference", _MAX_REFERENCE, required=False
    )
    rows = _decode(store.get_settings().get(_STORAGE_KEY))
    if any(row["submission_id"] == submission_id for row in rows):
        raise ValidationError("Submission ID already exists.")
    if len(rows) >= _MAX_SUBMISSIONS:
        raise ValidationError("At most 100 project submissions can be stored.")
    row = {
        "submission_id": submission_id, "project_id": project_id,
        "summary": summary, "artifact_reference": artifact_reference,
        "submitted_at": datetime.now(UTC).isoformat(), "status": "submitted",
        "feedback": "", "rubric": [],
    }
    store.set_setting(_STORAGE_KEY, [*rows, row])
    return list_submissions(store)[0]


def review_submission(
    store: ProgressStore, submission_id: str, feedback: str,
    scores: dict[str, int],
) -> tuple[ProjectSubmission, RubricResult]:
    """Attach human-readable feedback and rubric scores; never executes artifacts."""
    if not isinstance(scores, dict):
        raise ValidationError(
            "Rubric scores must map criterion names to integer scores."
        )
    feedback = _text(feedback, "Feedback", _MAX_TEXT, required=False)
    rows = _decode(store.get_settings().get(_STORAGE_KEY))
    target = next((row for row in rows if row["submission_id"] == submission_id), None)
    if target is None:
        raise ValidationError(f"Unknown project submission '{submission_id}'.")
    result = score_project_rubric(target["project_id"], scores)
    target["status"] = "reviewed"
    target["feedback"] = feedback
    target["rubric"] = [[key, value] for key, value in sorted(scores.items())]
    store.set_setting(_STORAGE_KEY, rows)
    updated = next(item for item in list_submissions(store) if item.submission_id == submission_id)
    return updated, result
