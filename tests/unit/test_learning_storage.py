"""Tests for local SQLite progress persistence and portable exports."""

import json
import sqlite3

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.learning.learning import assess_answers
from python_toolkit.modules.learning.storage import ProgressStore


def test_database_migrates_and_persists_assessments(tmp_path) -> None:
    database = tmp_path / "nested" / "progress.sqlite3"
    store = ProgressStore(database)
    result = assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    first = store.record_assessment(result)
    assert first.lessons[0].attempts == 1
    assert first.lessons[0].completed is True

    reopened = ProgressStore(database)
    saved = reopened.load_progress().lessons[0]
    assert saved.attempts == 1
    assert saved.best_score_percent == 100
    assert saved.completed is True
    with sqlite3.connect(database) as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 1
        assert connection.execute("SELECT COUNT(*) FROM learning_attempts").fetchone()[0] == 1


def test_best_score_and_completion_never_regress(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    store.record_assessment(assess_answers("basics", {"basics-1": "b", "basics-2": "#"}))
    store.record_assessment(assess_answers("basics", {"basics-1": "a"}))
    item = store.load_progress().lessons[0]
    assert item.attempts == 2
    assert item.best_score_percent == 100
    assert item.completed is True


def test_settings_round_trip_and_validation(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    store.set_setting("theme", "dark")
    store.set_setting("lesson_reminders", False)
    assert store.get_settings() == {
        "language": "en", "show_hints": True, "theme": "dark", "lesson_reminders": False
    }
    with pytest.raises(ValidationError):
        store.set_setting("", "bad")
    with pytest.raises(ValidationError):
        store.set_setting("not-finite", float("nan"))


def test_export_import_round_trip(tmp_path) -> None:
    source = ProgressStore(tmp_path / "source.db")
    source.record_assessment(
        assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    )
    source.set_setting("language", "fa")
    export_path = tmp_path / "backup.json"
    source.export_json(export_path)

    destination = ProgressStore(tmp_path / "destination.db")
    destination.import_json(export_path)
    assert destination.load_progress() == source.load_progress()
    with sqlite3.connect(tmp_path / "destination.db") as connection:
        assert connection.execute("SELECT COUNT(*) FROM learning_attempts").fetchone()[0] == 1
    destination.import_json(export_path)
    with sqlite3.connect(tmp_path / "destination.db") as connection:
        assert connection.execute("SELECT COUNT(*) FROM learning_attempts").fetchone()[0] == 1
    assert destination.get_settings() == {
        "language": "fa", "show_hints": True
    }


def test_export_refuses_overwrite_unless_explicit(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    target = tmp_path / "backup.json"
    target.write_text("keep me", encoding="utf-8")
    with pytest.raises(ValidationError, match="already exists"):
        store.export_json(target)
    assert target.read_text(encoding="utf-8") == "keep me"
    store.export_json(target, overwrite=True)
    assert json.loads(target.read_text(encoding="utf-8"))["schema_version"] == 2


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"schema_version": 2, "progress": [], "settings": {}},
        {"schema_version": 2, "progress": [{"lesson_id": "missing"}], "settings": {}},
        {
            "schema_version": 2,
            "progress": [
                {"lesson_id": "basics", "attempts": True, "best_score_percent": 10,
                 "completed": False}
            ],
            "attempts": [], "settings": {},
        },
        {
            "schema_version": 2,
            "progress": [
                {"lesson_id": "basics", "attempts": 1, "best_score_percent": 101,
                 "completed": False}
            ],
            "attempts": [], "settings": {},
        },
        {
            "schema_version": 2,
            "progress": [
                {"lesson_id": "basics", "attempts": 1, "best_score_percent": 10**400,
                 "completed": False}
            ],
            "attempts": [], "settings": {},
        },
    ],
)
def test_import_rejects_invalid_payload_without_mutation(tmp_path, payload) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    store.set_setting("keep", True)
    source = tmp_path / "invalid.json"
    source.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValidationError):
        store.import_json(source)
    assert store.get_settings() == {"language": "en", "show_hints": True, "keep": True}
    assert store.load_progress().lessons == ()


def test_import_merge_and_explicit_replace(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    store.set_setting("old", 1)
    incoming = tmp_path / "incoming.json"
    incoming.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "progress": [
                    {"lesson_id": "variables", "attempts": 2,
                     "best_score_percent": 50, "completed": False}
                ],
                "attempts": [
                    {
                        "attempt_uid": "11111111111111111111111111111111",
                        "lesson_id": "variables",
                        "score_percent": 50,
                        "correct_count": 1,
                        "total_count": 2,
                        "passed": False,
                        "created_at": "2026-12-21 10:00:00",
                    },
                    {
                        "attempt_uid": "22222222222222222222222222222222",
                        "lesson_id": "variables",
                        "score_percent": 50,
                        "correct_count": 1,
                        "total_count": 2,
                        "passed": False,
                        "created_at": "2026-12-21 10:01:00",
                    },
                ],
                "settings": {"new": 2},
            }
        ),
        encoding="utf-8",
    )
    store.import_json(incoming)
    assert store.get_settings() == {
        "language": "en", "show_hints": True, "old": 1, "new": 2
    }
    store.import_json(incoming, replace=True)
    assert store.get_settings() == {
        "language": "en", "show_hints": True, "new": 2
    }
    assert [item.lesson_id for item in store.load_progress().lessons] == ["variables"]


def test_future_database_schema_is_rejected(tmp_path) -> None:
    database = tmp_path / "future.db"
    with sqlite3.connect(database) as connection:
        connection.execute("PRAGMA user_version = 99")
    with pytest.raises(ValidationError, match="newer"):
        ProgressStore(database)


def test_import_rejects_symlink_source(tmp_path) -> None:
    real = tmp_path / "real.json"
    real.write_text(
        '{"schema_version":2,"progress":[],"attempts":[],"settings":{}}',
        encoding="utf-8",
    )
    link = tmp_path / "link.json"
    try:
        link.symlink_to(real)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are unavailable on this platform.")
    store = ProgressStore(tmp_path / "progress.db")
    with pytest.raises(ValidationError, match="symbolic link"):
        store.import_json(link)


def test_import_rejects_boolean_schema_version(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    source = tmp_path / "boolean-version.json"
    source.write_text(
        json.dumps({"schema_version": True, "progress": [], "settings": {}}),
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="schema version"):
        store.import_json(source)


def test_import_enforces_size_limit_while_reading(tmp_path) -> None:
    from python_toolkit.modules.learning.storage import MAX_EXPORT_BYTES

    store = ProgressStore(tmp_path / "progress.db")
    source = tmp_path / "oversized.json"
    source.write_text(" " * (MAX_EXPORT_BYTES + 1), encoding="utf-8")
    with pytest.raises(ValidationError, match="1 MB"):
        store.import_json(source)


def test_export_overwrite_keeps_existing_file_without_flag(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    target = tmp_path / "backup.json"
    target.write_text("original", encoding="utf-8")
    with pytest.raises(ValidationError, match="already exists"):
        store.export_json(target)
    assert target.read_text(encoding="utf-8") == "original"



def test_backup_does_not_export_or_override_effective_defaults(tmp_path) -> None:
    source = ProgressStore(tmp_path / "source.db")
    backup = tmp_path / "defaults.json"
    source.export_json(backup)
    assert json.loads(backup.read_text(encoding="utf-8"))["settings"] == {}

    destination = ProgressStore(tmp_path / "destination.db")
    destination.set_setting("language", "fa")
    destination.import_json(backup)
    assert destination.get_settings() == {"language": "fa", "show_hints": True}


def test_import_merge_reconciles_distinct_attempt_histories(tmp_path) -> None:
    first_source = ProgressStore(tmp_path / "first.db")
    first_source.record_assessment(assess_answers("basics", {"basics-1": "a"}))
    first_backup = tmp_path / "first.json"
    first_source.export_json(first_backup)

    second_source = ProgressStore(tmp_path / "second.db")
    second_source.record_assessment(assess_answers("basics", {"basics-1": "a"}))
    second_source.record_assessment(
        assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    )
    second_backup = tmp_path / "second.json"
    second_source.export_json(second_backup)

    destination = ProgressStore(tmp_path / "destination.db")
    destination.import_json(first_backup)
    destination.import_json(second_backup)
    progress = destination.load_progress().lessons[0]
    assert progress.attempts == 3
    assert progress.best_score_percent == 100
    assert progress.completed is True
    destination.import_json(second_backup)
    assert destination.load_progress().lessons[0].attempts == 3
    with sqlite3.connect(tmp_path / "destination.db") as connection:
        assert connection.execute("SELECT COUNT(*) FROM learning_attempts").fetchone()[0] == 3


def test_import_rejects_conflicting_reused_attempt_id(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    store.record_assessment(assess_answers("basics", {"basics-1": "a"}))
    backup = tmp_path / "backup.json"
    store.export_json(backup)
    payload = json.loads(backup.read_text(encoding="utf-8"))
    payload["progress"][0]["best_score_percent"] = 50
    payload["attempts"][0]["score_percent"] = 50
    payload["attempts"][0]["correct_count"] = 1
    backup.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ValidationError, match="conflicts"):
        store.import_json(backup)
    assert store.load_progress().lessons[0].best_score_percent == 0
    with sqlite3.connect(tmp_path / "progress.db") as connection:
        assert connection.execute("SELECT COUNT(*) FROM learning_attempts").fetchone()[0] == 1



def test_settings_are_bounded_to_one_hundred_keys(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    for index in range(100):
        store.set_setting(f"setting-{index}", index)
    with pytest.raises(ValidationError, match="At most 100"):
        store.set_setting("setting-overflow", True)
    store.set_setting("setting-0", "updated")
    assert store.get_settings()["setting-0"] == "updated"

    incoming = tmp_path / "too-many-settings.json"
    incoming.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "progress": [],
                "attempts": [],
                "settings": {"new-setting": True},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="100-setting limit"):
        store.import_json(incoming)
    assert len(store.get_settings()) == 102


@pytest.mark.parametrize(
    "payload",
    [
        '{"schema_version":2,"schema_version":2,"progress":[],"attempts":[],"settings":{}}',
        '{"schema_version":2,"progress":[],"attempts":[],"settings":{"x":NaN}}',
    ],
)
def test_import_rejects_non_strict_json(tmp_path, payload: str) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    source = tmp_path / "invalid.json"
    source.write_text(payload, encoding="utf-8")
    with pytest.raises(ValidationError, match="valid UTF-8 JSON"):
        store.import_json(source)


def test_database_path_rejects_symbolic_link(tmp_path) -> None:
    real_database = tmp_path / "real-progress.db"
    ProgressStore(real_database)
    linked_database = tmp_path / "linked-progress.db"
    try:
        linked_database.symlink_to(real_database)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is unavailable on this runner.")
    with pytest.raises(ValidationError, match="symbolic link"):
        ProgressStore(linked_database)



def test_adaptive_history_does_not_consume_user_settings_quota(tmp_path) -> None:
    store = ProgressStore(tmp_path / "progress.db")
    for index in range(100):
        store.set_setting(f"user-setting-{index}", index)
    result = assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    store.record_assessment(result)
    correct, attempts = store.load_exercise_performance("basics")
    assert correct == {"basics-1": 1, "basics-2": 1}
    assert attempts == {"basics-1": 1, "basics-2": 1}
    with pytest.raises(ValidationError, match="reserved internal"):
        store.set_setting("adaptive-performance:basics", {})


def test_review_cards_can_be_saved_when_user_settings_quota_is_full(tmp_path) -> None:
    from datetime import UTC, datetime

    from python_toolkit.modules.learning.adaptive import ReviewState, schedule_review

    store = ProgressStore(tmp_path / "progress.db")
    for index in range(100):
        store.set_setting(f"user-setting-{index}", index)
    state = schedule_review(
        ReviewState("basics"), 4, now=datetime(2026, 1, 1, tzinfo=UTC)
    )
    store.save_review_state(state)
    assert store.load_review_states() == (state,)



def test_export_import_preserves_adaptive_performance_without_exposing_internal_settings(
    tmp_path,
) -> None:
    source = ProgressStore(tmp_path / "source.db")
    source.record_assessment(
        assess_answers("basics", {"basics-1": "b", "basics-2": "#"})
    )
    backup = tmp_path / "adaptive.json"
    source.export_json(backup)

    destination = ProgressStore(tmp_path / "destination.db")
    destination.import_json(backup)
    assert destination.load_exercise_performance("basics") == (
        {"basics-1": 1, "basics-2": 1},
        {"basics-1": 1, "basics-2": 1},
    )
    assert all(
        not key.startswith("adaptive-") for key in destination.get_settings()
    )
