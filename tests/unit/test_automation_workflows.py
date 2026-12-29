"""Tests for safe scheduling, folder watching, and pipelines."""
from datetime import UTC, datetime

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.automation.workflows import (
    PipelineStep, Schedule, compare_snapshots, next_schedule, run_pipeline, snapshot_folder,
)


def test_schedule_advances_from_due_without_drift():
    schedule = Schedule("daily", 86400, "2026-01-01T00:00:00+00:00")
    result = next_schedule(schedule, now=datetime(2026, 1, 3, 12, tzinfo=UTC))
    assert result.next_run_at == "2026-01-04T00:00:00+00:00"


def test_schedule_rejects_unbounded_interval_and_naive_time():
    with pytest.raises(ValidationError):
        next_schedule(Schedule("bad", 1, "2026-01-01T00:00:00+00:00"))
    with pytest.raises(ValidationError):
        next_schedule(Schedule("bad", 60, "2026-01-01T00:00:00"))


def test_folder_watcher_detects_create_modify_delete(tmp_path):
    a = tmp_path / "a.txt"
    a.write_text("before", encoding="utf-8")
    before = snapshot_folder(tmp_path)
    a.write_text("after", encoding="utf-8")
    (tmp_path / "b.txt").write_text("new", encoding="utf-8")
    after = snapshot_folder(tmp_path)
    events = compare_snapshots(before, after)
    assert [(event.kind, event.relative_path) for event in events] == [
        ("modified", "a.txt"), ("created", "b.txt")
    ]
    a.unlink()
    final = snapshot_folder(tmp_path)
    assert compare_snapshots(after, final)[0].kind == "deleted"


def test_pipeline_runs_only_fixed_read_only_steps(tmp_path):
    source = tmp_path / "module.py"
    source.write_text("def hello():\n    return 1\n", encoding="utf-8")
    report = run_pipeline((
        PipelineStep("file-hash", str(source)),
        PipelineStep("python-inspect", str(source)),
    ))
    assert report.completed_steps == 2
    assert "functions" in report.results[1][1]
    with pytest.raises(ValidationError, match="Unsupported"):
        run_pipeline((PipelineStep("shell", "echo unsafe"),))


def test_folder_snapshot_respects_file_limit(tmp_path):
    (tmp_path / "a").write_text("a", encoding="utf-8")
    (tmp_path / "b").write_text("b", encoding="utf-8")
    report = snapshot_folder(tmp_path, max_files=1)
    assert len(report.entries) == 1 and report.truncated



def test_persistent_watch_state_survives_restart_and_reports_changes(tmp_path):
    from python_toolkit.modules.automation.workflows import WatchStateStore

    root = tmp_path / "watched"
    root.mkdir()
    target = root / "notes.txt"
    target.write_text("first", encoding="utf-8")
    store_path = tmp_path / "state" / "watch.json"

    first_store = WatchStateStore(store_path)
    assert first_store.update(snapshot_folder(root)) == ()

    target.write_text("second", encoding="utf-8")
    (root / "new.txt").write_text("new", encoding="utf-8")
    restarted_store = WatchStateStore(store_path)
    events = restarted_store.update(snapshot_folder(root))
    assert [(event.kind, event.relative_path) for event in events] == [
        ("modified", "notes.txt"),
        ("created", "new.txt"),
    ]
    restored = WatchStateStore(store_path).load(expected_root=root)
    assert restored is not None
    assert {entry.relative_path for entry in restored.entries} == {"notes.txt", "new.txt"}


def test_persistent_watch_state_rejects_truncated_and_tampered_state(tmp_path):
    import json

    from python_toolkit.modules.automation.workflows import WatchStateStore

    root = tmp_path / "watched"
    root.mkdir()
    store = WatchStateStore(tmp_path / "watch.json")
    with pytest.raises(ValidationError, match="complete"):
        store.save(snapshot_folder(root, max_files=1).__class__(str(root), (), True))

    store.path.write_text(json.dumps({
        "schema_version": 1,
        "root": str(root),
        "entries": [{
            "relative_path": "../outside.txt",
            "size": 1,
            "modified_ns": 1,
            "sha256": "0" * 64,
        }],
        "truncated": False,
    }), encoding="utf-8")
    with pytest.raises(ValidationError, match="outside allowed bounds"):
        store.load()



def test_persistent_watch_state_rejects_dot_relative_paths(tmp_path):
    from python_toolkit.modules.automation.workflows import (
        WatchEntry, WatchSnapshot, WatchStateStore,
    )

    root = tmp_path / "watched"
    root.mkdir()
    store = WatchStateStore(tmp_path / "watch.json")
    snapshot = WatchSnapshot(
        str(root), (WatchEntry(".", 0, 0, "0" * 64),), False
    )
    with pytest.raises(ValidationError, match="outside allowed bounds"):
        store.save(snapshot)
