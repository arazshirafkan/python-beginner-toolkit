"""Local SQLite persistence, versioned exports, and user preferences."""

from __future__ import annotations

import json
from datetime import datetime
import math
import os
import sqlite3
import tempfile
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.adaptive import ReviewState
from python_toolkit.modules.learning.learning import (
    LESSONS,
    AssessmentItem,
    AssessmentResult,
    LearningProgress,
    LessonProgress,
    get_lesson,
)

EXPORT_VERSION = 2
MAX_EXPORT_BYTES = 1_000_000
MAX_SETTING_BYTES = 16_384
MAX_SETTINGS = 100
_LESSON_IDS = {lesson.id for lesson in LESSONS}
DEFAULT_SETTINGS: dict[str, Any] = {"language": "en", "show_hints": True}
_INTERNAL_SETTING_PREFIXES = ("adaptive-review:", "adaptive-performance:")


def _is_internal_setting(key: str) -> bool:
    return key.startswith(_INTERNAL_SETTING_PREFIXES)


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate keys instead of silently accepting the last value."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key '{key}'.")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON constant '{value}' is not allowed.")


def default_database_path() -> Path:
    """Return the per-user database path without creating it."""
    return Path.home() / ".python-beginner-toolkit" / "progress.sqlite3"


class ProgressStore:
    """Versioned SQLite storage for learning progress and JSON-compatible settings."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path).expanduser()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        if self.database_path.is_symlink():
            raise ValidationError("The database path must not be a symbolic link.")
        self._migrate()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    @contextmanager
    def _session(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _migrate(self) -> None:
        with self._session() as connection:
            version = int(connection.execute("PRAGMA user_version").fetchone()[0])
            if version > 1:
                raise ValidationError(
                    f"Database schema version {version} is newer than supported version 1."
                )
            if version == 0:
                connection.executescript(
                    """
                    BEGIN IMMEDIATE;
                    CREATE TABLE learning_progress (
                        lesson_id TEXT PRIMARY KEY,
                        attempts INTEGER NOT NULL CHECK(attempts >= 0),
                        best_score_percent REAL NOT NULL
                            CHECK(best_score_percent >= 0 AND best_score_percent <= 100),
                        completed INTEGER NOT NULL CHECK(completed IN (0, 1))
                    );
                    CREATE TABLE learning_attempts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        attempt_uid TEXT NOT NULL UNIQUE,
                        lesson_id TEXT NOT NULL REFERENCES learning_progress(lesson_id)
                            ON DELETE CASCADE,
                        score_percent REAL NOT NULL
                            CHECK(score_percent >= 0 AND score_percent <= 100),
                        correct_count INTEGER NOT NULL CHECK(correct_count >= 0),
                        total_count INTEGER NOT NULL CHECK(total_count > 0),
                        passed INTEGER NOT NULL CHECK(passed IN (0, 1)),
                        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    );
                    CREATE INDEX idx_learning_attempts_lesson
                        ON learning_attempts(lesson_id, id);
                    CREATE TABLE settings (
                        key TEXT PRIMARY KEY,
                        value_json TEXT NOT NULL
                    );
                    PRAGMA user_version = 1;
                    COMMIT;
                    """
                )

    def load_progress(self) -> LearningProgress:
        with self._session() as connection:
            rows = connection.execute(
                "SELECT lesson_id, attempts, best_score_percent, completed "
                "FROM learning_progress"
            ).fetchall()
        ordered = {row["lesson_id"]: row for row in rows}
        return LearningProgress(
            tuple(
                LessonProgress(
                    lesson.id,
                    int(ordered[lesson.id]["attempts"]),
                    float(ordered[lesson.id]["best_score_percent"]),
                    bool(ordered[lesson.id]["completed"]),
                )
                for lesson in LESSONS
                if lesson.id in ordered
            )
        )

    def record_assessment(self, result: AssessmentResult) -> LearningProgress:
        if result.lesson_id not in _LESSON_IDS:
            raise ValidationError("Assessment references an unknown lesson.")
        if (
            type(result.correct_count) is not int
            or type(result.total_count) is not int
            or result.total_count <= 0
            or not 0 <= result.correct_count <= result.total_count
        ):
            raise ValidationError("Assessment counts are invalid.")
        lesson = get_lesson(result.lesson_id)
        exercise_ids = {exercise.id for exercise in lesson.exercises}
        if (
            not isinstance(result.items, tuple)
            or len(result.items) != len(exercise_ids)
            or any(
                not isinstance(item, AssessmentItem)
                or not isinstance(item.exercise_id, str)
                or item.exercise_id not in exercise_ids
                or type(item.is_correct) is not bool
                for item in result.items
            )
            or {item.exercise_id for item in result.items} != exercise_ids
        ):
            raise ValidationError("Assessment exercise results are incomplete or invalid.")
        item_correct_count = sum(item.is_correct for item in result.items)
        if (
            result.total_count != len(exercise_ids)
            or result.correct_count != item_correct_count
        ):
            raise ValidationError("Assessment totals do not match exercise-level results.")
        score = float(result.score_percent)
        expected_score = result.correct_count / result.total_count * 100
        if (
            not math.isfinite(score)
            or not 0 <= score <= 100
            or not math.isclose(score, expected_score, abs_tol=1e-9)
            or type(result.passed) is not bool
            or result.passed != (result.correct_count == result.total_count)
        ):
            raise ValidationError("Assessment score or completion state is inconsistent.")
        with self._session() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                """
                INSERT INTO learning_progress
                    (lesson_id, attempts, best_score_percent, completed)
                VALUES (?, 1, ?, ?)
                ON CONFLICT(lesson_id) DO UPDATE SET
                    attempts = learning_progress.attempts + 1,
                    best_score_percent = MAX(
                        learning_progress.best_score_percent, excluded.best_score_percent
                    ),
                    completed = MAX(learning_progress.completed, excluded.completed)
                """,
                (result.lesson_id, score, int(result.passed)),
            )
            connection.execute(
                """
                INSERT INTO learning_attempts
                    (attempt_uid, lesson_id, score_percent, correct_count, total_count, passed)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    uuid.uuid4().hex,
                    result.lesson_id,
                    score,
                    result.correct_count,
                    result.total_count,
                    int(result.passed),
                ),
            )
            performance_key = "adaptive-performance:" + result.lesson_id
            stored = connection.execute(
                "SELECT value_json FROM settings WHERE key = ?", (performance_key,)
            ).fetchone()
            if stored is None:
                correct_counts = {exercise_id: 0 for exercise_id in exercise_ids}
                attempt_counts = {exercise_id: 0 for exercise_id in exercise_ids}
            else:
                try:
                    performance = json.loads(stored["value_json"])
                    correct_counts = performance["correct_counts"]
                    attempt_counts = performance["attempt_counts"]
                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    raise ValidationError(
                        "Stored adaptive exercise performance is invalid."
                    ) from error
                if (
                    not isinstance(correct_counts, dict)
                    or not isinstance(attempt_counts, dict)
                    or set(correct_counts) != exercise_ids
                    or set(attempt_counts) != exercise_ids
                    or any(
                        type(attempt_counts[key]) is not int
                        or not 0 <= attempt_counts[key] <= 1_000_000
                        or type(correct_counts[key]) is not int
                        or not 0 <= correct_counts[key] <= attempt_counts[key]
                        for key in exercise_ids
                    )
                ):
                    raise ValidationError(
                        "Stored adaptive exercise performance is outside allowed bounds."
                    )
            for item in result.items:
                attempt_counts[item.exercise_id] += 1
                if item.is_correct:
                    correct_counts[item.exercise_id] += 1
            encoded_performance = json.dumps(
                {"correct_counts": correct_counts, "attempt_counts": attempt_counts},
                ensure_ascii=False,
                allow_nan=False,
            )
            if len(encoded_performance.encode("utf-8")) > MAX_SETTING_BYTES:
                raise ValidationError("Adaptive exercise performance exceeds the setting limit.")
            if stored is None:
                internal_count = int(
                    connection.execute(
                        "SELECT COUNT(*) FROM settings WHERE key LIKE 'adaptive-performance:%'"
                    ).fetchone()[0]
                )
                if internal_count >= len(LESSONS):
                    raise ValidationError("Adaptive performance storage reached its lesson limit.")
            connection.execute(
                "INSERT INTO settings(key, value_json) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                (performance_key, encoded_performance),
            )
        return self.load_progress()

    def load_exercise_performance(
        self, lesson_id: str
    ) -> tuple[dict[str, int], dict[str, int]]:
        """Return persisted correct/attempt counts for each exercise in a lesson."""
        lesson = get_lesson(lesson_id)
        exercise_ids = {exercise.id for exercise in lesson.exercises}
        key = "adaptive-performance:" + lesson_id
        settings = self._get_stored_settings()
        value = settings.get(key)
        if value is None:
            empty = {exercise_id: 0 for exercise_id in exercise_ids}
            return empty.copy(), empty
        if not isinstance(value, dict):
            raise ValidationError("Stored adaptive exercise performance is invalid.")
        correct = value.get("correct_counts")
        attempts = value.get("attempt_counts")
        if (
            not isinstance(correct, dict)
            or not isinstance(attempts, dict)
            or set(correct) != exercise_ids
            or set(attempts) != exercise_ids
            or any(
                type(attempts[item]) is not int
                or not 0 <= attempts[item] <= 1_000_000
                or type(correct[item]) is not int
                or not 0 <= correct[item] <= attempts[item]
                for item in exercise_ids
            )
        ):
            raise ValidationError("Stored adaptive exercise performance is outside allowed bounds.")
        return dict(correct), dict(attempts)

    def load_review_states(self) -> tuple[ReviewState, ...]:
        """Load validated adaptive-review cards from local settings storage."""

        settings = self._get_stored_settings()
        states = []
        for key, value in settings.items():
            if not key.startswith("adaptive-review:"):
                continue
            if not isinstance(value, dict):
                raise ValidationError("Stored adaptive review state is invalid.")
            lesson_id = key.removeprefix("adaptive-review:")
            try:
                state = ReviewState(
                    lesson_id=lesson_id,
                    repetitions=value["repetitions"],
                    interval_days=value["interval_days"],
                    ease_factor=value["ease_factor"],
                    due_at=value["due_at"],
                    last_quality=value["last_quality"],
                )
            except (KeyError, TypeError) as error:
                raise ValidationError("Stored adaptive review state is invalid.") from error
            if (
                type(state.repetitions) is not int or state.repetitions < 0
                or type(state.interval_days) is not int or not 0 <= state.interval_days <= 365
                or isinstance(state.ease_factor, bool)
                or not isinstance(state.ease_factor, (int, float))
                or not math.isfinite(float(state.ease_factor))
                or not 1.3 <= state.ease_factor <= 3.0
                or (state.last_quality is not None and (
                    type(state.last_quality) is not int or not 0 <= state.last_quality <= 5
                ))
                or (state.due_at is not None and not isinstance(state.due_at, str))
            ):
                raise ValidationError("Stored adaptive review state is outside allowed bounds.")
            states.append(state)
        return tuple(sorted(states, key=lambda item: item.lesson_id))

    def save_review_state(self, state: Any) -> None:
        """Persist one validated adaptive-review card without a schema migration."""
        from python_toolkit.modules.learning.adaptive import ReviewState, schedule_review

        if not isinstance(state, ReviewState):
            raise ValidationError("Review state must be a ReviewState value.")
        if state.due_at is not None:
            if not isinstance(state.due_at, str):
                raise ValidationError("Review due date must be an ISO-8601 timestamp.")
            try:
                due_at = datetime.fromisoformat(state.due_at)
            except ValueError as error:
                raise ValidationError("Review due date must be an ISO-8601 timestamp.") from error
            if due_at.tzinfo is None:
                raise ValidationError("Review due date must include a timezone.")
        # schedule_review performs domain and timestamp-independent range validation.
        schedule_review(
            ReviewState(state.lesson_id, state.repetitions, state.interval_days,
                        state.ease_factor, None, state.last_quality),
            3,
        )
        key = "adaptive-review:" + state.lesson_id
        encoded = json.dumps(
            {
                "repetitions": state.repetitions,
                "interval_days": state.interval_days,
                "ease_factor": state.ease_factor,
                "due_at": state.due_at,
                "last_quality": state.last_quality,
            },
            ensure_ascii=False,
            allow_nan=False,
        )
        if len(encoded.encode("utf-8")) > MAX_SETTING_BYTES:
            raise ValidationError("Adaptive review state exceeds the setting limit.")
        with self._session() as connection:
            exists = connection.execute(
                "SELECT 1 FROM settings WHERE key = ?", (key,)
            ).fetchone() is not None
            internal_count = int(
                connection.execute(
                    "SELECT COUNT(*) FROM settings "
                    "WHERE key LIKE 'adaptive-review:%' "
                    "OR key LIKE 'adaptive-performance:%'"
                ).fetchone()[0]
            )
            if not exists and internal_count >= 2 * len(LESSONS):
                raise ValidationError("Adaptive settings reached their storage limit.")
            connection.execute(
                "INSERT INTO settings(key, value_json) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                (key, encoded),
            )

    def _get_stored_settings(self) -> dict[str, Any]:
        with self._session() as connection:
            rows = connection.execute("SELECT key, value_json FROM settings").fetchall()
        return {row["key"]: json.loads(row["value_json"]) for row in rows}

    def get_settings(self) -> dict[str, Any]:
        settings = DEFAULT_SETTINGS.copy()
        settings.update({
            key: value
            for key, value in self._get_stored_settings().items()
            if not _is_internal_setting(key)
        })
        return settings

    def set_setting(self, key: str, value: Any) -> None:
        if not isinstance(key, str) or not key or len(key) > 80:
            raise ValidationError("Setting keys must contain 1 to 80 characters.")
        if _is_internal_setting(key):
            raise ValidationError("Setting key uses a reserved internal namespace.")
        try:
            encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as error:
            raise ValidationError("Setting values must be finite JSON-compatible data.") from error
        if len(encoded.encode("utf-8")) > MAX_SETTING_BYTES:
            raise ValidationError("Setting value exceeds the 16 KiB limit.")
        with self._session() as connection:
            setting_count = int(connection.execute(
                "SELECT COUNT(*) FROM settings "
                "WHERE key NOT LIKE 'adaptive-review:%' "
                "AND key NOT LIKE 'adaptive-performance:%'"
            ).fetchone()[0])
            exists = connection.execute(
                "SELECT 1 FROM settings WHERE key = ?", (key,)
            ).fetchone() is not None
            if not exists and setting_count >= MAX_SETTINGS:
                raise ValidationError("At most 100 local settings can be stored.")
            connection.execute(
                "INSERT INTO settings(key, value_json) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                (key, encoded),
            )

    def export_json(self, destination: str | Path, *, overwrite: bool = False) -> Path:
        target = Path(destination).expanduser()
        if target.exists() and not overwrite:
            raise ValidationError("Export destination already exists; use --overwrite.")
        with self._session() as connection:
            connection.execute("BEGIN")
            progress_rows = connection.execute(
                "SELECT lesson_id, attempts, best_score_percent, completed "
                "FROM learning_progress"
            ).fetchall()
            attempt_rows = connection.execute(
                "SELECT attempt_uid, lesson_id, score_percent, correct_count, "
                "total_count, passed, created_at FROM learning_attempts ORDER BY id"
            ).fetchall()
            settings_rows = connection.execute(
                "SELECT key, value_json FROM settings"
            ).fetchall()
        progress_by_lesson = {row["lesson_id"]: row for row in progress_rows}
        progress = LearningProgress(
            tuple(
                LessonProgress(
                    lesson.id,
                    int(progress_by_lesson[lesson.id]["attempts"]),
                    float(progress_by_lesson[lesson.id]["best_score_percent"]),
                    bool(progress_by_lesson[lesson.id]["completed"]),
                )
                for lesson in LESSONS
                if lesson.id in progress_by_lesson
            )
        )
        stored_settings = {
            row["key"]: json.loads(row["value_json"]) for row in settings_rows
        }
        if len(attempt_rows) > 10_000:
            raise ValidationError("Export is limited to 10,000 quiz attempts.")
        payload = {
            "schema_version": EXPORT_VERSION,
            "progress": [
                {
                    "lesson_id": item.lesson_id,
                    "attempts": item.attempts,
                    "best_score_percent": item.best_score_percent,
                    "completed": item.completed,
                }
                for item in progress.lessons
            ],
            "attempts": [
                {
                    "attempt_uid": row["attempt_uid"],
                    "lesson_id": row["lesson_id"],
                    "score_percent": row["score_percent"],
                    "correct_count": row["correct_count"],
                    "total_count": row["total_count"],
                    "passed": bool(row["passed"]),
                    "created_at": row["created_at"],
                }
                for row in attempt_rows
            ],
            "settings": stored_settings,
        }
        encoded = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if len(encoded.encode("utf-8")) > MAX_EXPORT_BYTES:
            raise ValidationError("Export exceeds the 1 MB backup limit.")
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=target.parent, prefix=f".{target.name}.",
                suffix=".tmp", delete=False,
            ) as temporary:
                temporary.write(encoded)
                temporary.flush()
                os.fsync(temporary.fileno())
                temporary_name = temporary.name
            if overwrite:
                os.replace(temporary_name, target)
            else:
                try:
                    os.link(temporary_name, target)
                except FileExistsError as error:
                    raise ValidationError(
                        "Export destination already exists; use --overwrite."
                    ) from error
                os.unlink(temporary_name)
        finally:
            if temporary_name and os.path.exists(temporary_name):
                os.unlink(temporary_name)
        return target

    def import_json(self, source: str | Path, *, replace: bool = False) -> LearningProgress:
        path = Path(source).expanduser()
        if path.is_symlink():
            raise ValidationError("Import source must not be a symbolic link.")
        if not path.is_file():
            raise ValidationError("Import source must be a regular file.")
        if path.stat().st_size > MAX_EXPORT_BYTES:
            raise ValidationError("Import file exceeds the 1 MB limit.")
        try:
            with path.open("r", encoding="utf-8") as source_file:
                raw_payload = source_file.read(MAX_EXPORT_BYTES + 1)
            if len(raw_payload.encode("utf-8")) > MAX_EXPORT_BYTES:
                raise ValidationError("Import file exceeds the 1 MB limit.")
            payload = json.loads(
                raw_payload,
                object_pairs_hook=_unique_json_object,
                parse_constant=_reject_json_constant,
            )
        except (OSError, UnicodeError, ValueError, RecursionError) as error:
            raise ValidationError("Import file must contain valid UTF-8 JSON.") from error
        progress_rows, attempt_rows, settings = _validate_export(payload)
        with self._session() as connection:
            connection.execute("BEGIN IMMEDIATE")
            if replace:
                connection.execute("DELETE FROM learning_attempts")
                connection.execute("DELETE FROM learning_progress")
                connection.execute("DELETE FROM settings")
            for item in progress_rows:
                connection.execute(
                    """
                    INSERT INTO learning_progress
                        (lesson_id, attempts, best_score_percent, completed)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(lesson_id) DO UPDATE SET
                        attempts = MAX(learning_progress.attempts, excluded.attempts),
                        best_score_percent = MAX(
                            learning_progress.best_score_percent, excluded.best_score_percent
                        ),
                        completed = MAX(learning_progress.completed, excluded.completed)
                    """,
                    (
                        item["lesson_id"], item["attempts"], item["best_score_percent"],
                        int(item["completed"]),
                    ),
                )
            for item in attempt_rows:
                existing = connection.execute(
                    """
                    SELECT lesson_id, score_percent, correct_count, total_count, passed, created_at
                    FROM learning_attempts WHERE attempt_uid = ?
                    """,
                    (item["attempt_uid"],),
                ).fetchone()
                if existing is not None:
                    existing_values = (
                        existing["lesson_id"],
                        float(existing["score_percent"]),
                        int(existing["correct_count"]),
                        int(existing["total_count"]),
                        bool(existing["passed"]),
                        existing["created_at"],
                    )
                    incoming_values = (
                        item["lesson_id"],
                        item["score_percent"],
                        item["correct_count"],
                        item["total_count"],
                        item["passed"],
                        item["created_at"],
                    )
                    if existing_values != incoming_values:
                        raise ValidationError(
                            "An imported attempt ID conflicts with stored history."
                        )
                    continue
                connection.execute(
                    """
                    INSERT INTO learning_attempts
                        (attempt_uid, lesson_id, score_percent, correct_count,
                         total_count, passed, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["attempt_uid"], item["lesson_id"], item["score_percent"],
                        item["correct_count"], item["total_count"], int(item["passed"]),
                        item["created_at"],
                    ),
                )
            connection.execute(
                """
                UPDATE learning_progress
                SET attempts = (
                        SELECT COUNT(*) FROM learning_attempts
                        WHERE learning_attempts.lesson_id = learning_progress.lesson_id
                    ),
                    best_score_percent = COALESCE((
                        SELECT MAX(score_percent) FROM learning_attempts
                        WHERE learning_attempts.lesson_id = learning_progress.lesson_id
                    ), 0.0),
                    completed = COALESCE((
                        SELECT MAX(passed) FROM learning_attempts
                        WHERE learning_attempts.lesson_id = learning_progress.lesson_id
                    ), 0)
                """
            )
            existing_setting_keys = {
                row["key"] for row in connection.execute("SELECT key FROM settings").fetchall()
            }
            merged_setting_keys = existing_setting_keys | set(settings)
            user_setting_count = sum(
                not _is_internal_setting(key) for key in merged_setting_keys
            )
            internal_setting_count = sum(
                _is_internal_setting(key) for key in merged_setting_keys
            )
            if user_setting_count > MAX_SETTINGS:
                raise ValidationError("Import would exceed the 100-setting limit.")
            if internal_setting_count > 2 * len(LESSONS):
                raise ValidationError("Import would exceed the adaptive setting limit.")
            for key, value in settings.items():
                encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
                connection.execute(
                    "INSERT INTO settings(key, value_json) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                    (key, encoded),
                )
        return self.load_progress()


def _validate_export(
    payload: Any,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    if (
        not isinstance(payload, dict)
        or type(payload.get("schema_version")) is not int
        or payload.get("schema_version") != EXPORT_VERSION
    ):
        raise ValidationError("Unsupported or invalid export schema version.")
    progress_data = payload.get("progress")
    attempt_data = payload.get("attempts")
    settings = payload.get("settings")
    if not isinstance(progress_data, list) or len(progress_data) > len(LESSONS):
        raise ValidationError("Export progress must be a bounded list.")
    if not isinstance(attempt_data, list) or len(attempt_data) > 10_000:
        raise ValidationError("Export attempts must be a bounded list of at most 10,000 entries.")
    if not isinstance(settings, dict):
        raise ValidationError("Export settings must be an object.")
    user_setting_count = sum(
        isinstance(key, str) and not _is_internal_setting(key) for key in settings
    )
    internal_setting_count = sum(
        isinstance(key, str) and _is_internal_setting(key) for key in settings
    )
    if user_setting_count > MAX_SETTINGS or internal_setting_count > 2 * len(LESSONS):
        raise ValidationError("Export settings exceed the local setting limits.")

    validated_progress: list[dict[str, Any]] = []
    seen_lessons: set[str] = set()
    for row in progress_data:
        if not isinstance(row, dict):
            raise ValidationError("Each progress entry must be an object.")
        lesson_id = row.get("lesson_id")
        attempts_count = row.get("attempts")
        score = row.get("best_score_percent")
        completed = row.get("completed")
        if not isinstance(lesson_id, str) or lesson_id not in _LESSON_IDS:
            raise ValidationError("Export contains an unknown or duplicate lesson ID.")
        if lesson_id in seen_lessons:
            raise ValidationError("Export contains an unknown or duplicate lesson ID.")
        if type(attempts_count) is not int or not 0 <= attempts_count <= 1_000_000:
            raise ValidationError("Progress attempts must be an integer from 0 to 1,000,000.")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValidationError("Best score must be a number from 0 to 100.")
        try:
            normalized_score = float(score)
        except OverflowError as error:
            raise ValidationError("Best score must be a finite number from 0 to 100.") from error
        if not math.isfinite(normalized_score) or not 0 <= normalized_score <= 100:
            raise ValidationError("Best score must be a finite number from 0 to 100.")
        if type(completed) is not bool:
            raise ValidationError("Progress completion must be a Boolean.")
        if completed and (attempts_count == 0 or score != 100):
            raise ValidationError("Completed progress must include a perfect recorded attempt.")
        seen_lessons.add(lesson_id)
        validated_progress.append(
            {
                "lesson_id": lesson_id,
                "attempts": attempts_count,
                "best_score_percent": normalized_score,
                "completed": completed,
            }
        )

    validated_attempts: list[dict[str, Any]] = []
    attempt_ids: set[str] = set()
    for attempt in attempt_data:
        if not isinstance(attempt, dict):
            raise ValidationError("Each attempt entry must be an object.")
        attempt_uid = attempt.get("attempt_uid")
        lesson_id = attempt.get("lesson_id")
        score = attempt.get("score_percent")
        correct_count = attempt.get("correct_count")
        total_count = attempt.get("total_count")
        passed = attempt.get("passed")
        created_at = attempt.get("created_at")
        if (
            not isinstance(attempt_uid, str)
            or len(attempt_uid) != 32
            or any(character not in "0123456789abcdef" for character in attempt_uid)
            or attempt_uid in attempt_ids
        ):
            raise ValidationError("Export contains an invalid or duplicate attempt ID.")
        if not isinstance(lesson_id, str) or lesson_id not in seen_lessons:
            raise ValidationError("Attempt references a lesson without progress.")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValidationError("Attempt score must be a finite number from 0 to 100.")
        try:
            normalized_score = float(score)
        except OverflowError as error:
            raise ValidationError("Attempt score must be a finite number from 0 to 100.") from error
        if not math.isfinite(normalized_score) or not 0 <= normalized_score <= 100:
            raise ValidationError("Attempt score must be a finite number from 0 to 100.")
        if (
            type(correct_count) is not int
            or type(total_count) is not int
            or total_count <= 0
            or not 0 <= correct_count <= total_count
        ):
            raise ValidationError("Attempt answer counts are invalid.")
        expected_score = correct_count / total_count * 100
        if not math.isclose(float(score), expected_score, abs_tol=1e-9):
            raise ValidationError("Attempt score does not match its answer counts.")
        if type(passed) is not bool or passed != (correct_count == total_count):
            raise ValidationError("Attempt completion flag is inconsistent with its answer counts.")
        if not isinstance(created_at, str) or len(created_at) > 32:
            raise ValidationError("Attempt timestamp is invalid.")
        attempt_ids.add(attempt_uid)
        validated_attempts.append(
            {
                "attempt_uid": attempt_uid,
                "lesson_id": lesson_id,
                "score_percent": normalized_score,
                "correct_count": correct_count,
                "total_count": total_count,
                "passed": passed,
                "created_at": created_at,
            }
        )

    attempts_by_lesson: dict[str, list[dict[str, Any]]] = {}
    for item in validated_attempts:
        attempts_by_lesson.setdefault(item["lesson_id"], []).append(item)
    for item in validated_progress:
        lesson_attempts = attempts_by_lesson.get(item["lesson_id"], [])
        if len(lesson_attempts) != item["attempts"]:
            raise ValidationError("Progress attempt count does not match attempt history.")
        best_score = max(
            (attempt["score_percent"] for attempt in lesson_attempts), default=0.0
        )
        completed = any(attempt["passed"] for attempt in lesson_attempts)
        if (
            not math.isclose(item["best_score_percent"], best_score, abs_tol=1e-9)
            or item["completed"] != completed
        ):
            raise ValidationError("Progress summary does not match attempt history.")

    for key, value in settings.items():
        if not isinstance(key, str) or not key or len(key) > 80:
            raise ValidationError("Export contains an invalid setting key.")
        try:
            encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError, RecursionError) as error:
            raise ValidationError("Export settings must contain finite JSON data.") from error
        if len(encoded.encode("utf-8")) > MAX_SETTING_BYTES:
            raise ValidationError("An exported setting exceeds the 16 KiB limit.")
    return validated_progress, validated_attempts, settings
