"""Local SQLite persistence, versioned exports, and user preferences."""

from __future__ import annotations

import json
import math
import os
import sqlite3
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.learning import (
    LESSONS,
    LearningProgress,
    LessonProgress,
)

EXPORT_VERSION = 1
MAX_EXPORT_BYTES = 1_000_000
MAX_SETTING_BYTES = 16_384
_LESSON_IDS = {lesson.id for lesson in LESSONS}
DEFAULT_SETTINGS: dict[str, Any] = {"language": "en", "show_hints": True}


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

    def record_assessment(self, result: Any) -> LearningProgress:
        if result.lesson_id not in _LESSON_IDS:
            raise ValidationError("Assessment references an unknown lesson.")
        if result.total_count <= 0 or not 0 <= result.correct_count <= result.total_count:
            raise ValidationError("Assessment counts are invalid.")
        score = float(result.score_percent)
        if not 0 <= score <= 100:
            raise ValidationError("Assessment score must be between 0 and 100.")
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
                    (lesson_id, score_percent, correct_count, total_count, passed)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    result.lesson_id,
                    score,
                    result.correct_count,
                    result.total_count,
                    int(result.passed),
                ),
            )
        return self.load_progress()

    def get_settings(self) -> dict[str, Any]:
        with self._session() as connection:
            rows = connection.execute("SELECT key, value_json FROM settings").fetchall()
        settings = DEFAULT_SETTINGS.copy()
        settings.update({row["key"]: json.loads(row["value_json"]) for row in rows})
        return settings

    def set_setting(self, key: str, value: Any) -> None:
        if not isinstance(key, str) or not key or len(key) > 80:
            raise ValidationError("Setting keys must contain 1 to 80 characters.")
        try:
            encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as error:
            raise ValidationError("Setting values must be finite JSON-compatible data.") from error
        if len(encoded.encode("utf-8")) > MAX_SETTING_BYTES:
            raise ValidationError("Setting value exceeds the 16 KiB limit.")
        with self._session() as connection:
            connection.execute(
                "INSERT INTO settings(key, value_json) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                (key, encoded),
            )

    def export_json(self, destination: str | Path, *, overwrite: bool = False) -> Path:
        target = Path(destination).expanduser()
        if target.exists() and not overwrite:
            raise ValidationError("Export destination already exists; use --overwrite.")
        progress = self.load_progress()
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
            "settings": self.get_settings(),
        }
        encoded = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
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
            payload = json.loads(raw_payload)
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise ValidationError("Import file must contain valid UTF-8 JSON.") from error
        progress_rows, settings = _validate_export(payload)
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
            for key, value in settings.items():
                encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
                connection.execute(
                    "INSERT INTO settings(key, value_json) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                    (key, encoded),
                )
        return self.load_progress()


def _validate_export(payload: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if (
        not isinstance(payload, dict)
        or type(payload.get("schema_version")) is not int
        or payload.get("schema_version") != EXPORT_VERSION
    ):
        raise ValidationError("Unsupported or invalid export schema version.")
    rows = payload.get("progress")
    settings = payload.get("settings")
    if not isinstance(rows, list) or len(rows) > len(LESSONS):
        raise ValidationError("Export progress must be a bounded list.")
    if not isinstance(settings, dict) or len(settings) > 100:
        raise ValidationError("Export settings must be an object with at most 100 entries.")
    validated: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValidationError("Each progress entry must be an object.")
        lesson_id = row.get("lesson_id")
        attempts = row.get("attempts")
        score = row.get("best_score_percent")
        completed = row.get("completed")
        if not isinstance(lesson_id, str) or lesson_id not in _LESSON_IDS:
            raise ValidationError("Export contains an unknown or duplicate lesson ID.")
        if lesson_id in seen:
            raise ValidationError("Export contains an unknown or duplicate lesson ID.")
        if type(attempts) is not int or not 0 <= attempts <= 1_000_000:
            raise ValidationError("Progress attempts must be an integer from 0 to 1,000,000.")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValidationError("Best score must be a number from 0 to 100.")
        if not math.isfinite(float(score)) or not 0 <= score <= 100:
            raise ValidationError("Best score must be a finite number from 0 to 100.")
        if type(completed) is not bool:
            raise ValidationError("Progress completion must be a Boolean.")
        seen.add(lesson_id)
        validated.append(
            {
                "lesson_id": lesson_id,
                "attempts": attempts,
                "best_score_percent": float(score),
                "completed": completed,
            }
        )
    for key, value in settings.items():
        if not isinstance(key, str) or not key or len(key) > 80:
            raise ValidationError("Export contains an invalid setting key.")
        try:
            encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as error:
            raise ValidationError("Export settings must contain finite JSON data.") from error
        if len(encoded.encode("utf-8")) > MAX_SETTING_BYTES:
            raise ValidationError("An exported setting exceeds the 16 KiB limit.")
    return validated, settings
