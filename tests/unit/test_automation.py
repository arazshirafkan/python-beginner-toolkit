"""Tests for local CSV profiling, batch rename previews, and backup integrity."""

import json
import zipfile

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.automation import (
    create_backup,
    preview_backup_restore,
    preview_batch_rename,
    profile_csv,
    restore_backup,
)


def test_profile_csv_streams_rows_and_summarizes_numeric_columns(tmp_path) -> None:
    source = tmp_path / "metrics.csv"
    source.write_text("name,score,comment\nA,10,ok\nB,20,good\n", encoding="utf-8")
    report = profile_csv(source)
    assert report.row_count == 2
    assert report.columns == ("name", "score", "comment")
    assert report.numeric_columns[0].name == "score"
    assert report.numeric_columns[0].mean == 15


def test_profile_csv_rejects_duplicate_headers(tmp_path) -> None:
    source = tmp_path / "duplicate.csv"
    source.write_text("name,name\na,b\n", encoding="utf-8")
    with pytest.raises(ValidationError, match="unique"):
        profile_csv(source)


def test_profile_csv_enforces_row_limit(tmp_path) -> None:
    source = tmp_path / "large.csv"
    source.write_text("value\n1\n2\n3\n", encoding="utf-8")
    with pytest.raises(ValidationError, match="row profiling limit"):
        profile_csv(source, max_rows=2)


def test_batch_rename_is_preview_only_and_skips_symlinks(tmp_path) -> None:
    (tmp_path / "one.txt").write_text("one", encoding="utf-8")
    (tmp_path / "two.csv").write_text("two", encoding="utf-8")
    preview = preview_batch_rename(tmp_path, prefix="new-", extension=".txt")
    assert len(preview) == 1
    assert preview[0].destination.endswith("new-one.txt")
    assert (tmp_path / "one.txt").exists()
    assert not (tmp_path / "new-one.txt").exists()


def test_batch_rename_rejects_existing_destination(tmp_path) -> None:
    (tmp_path / "one.txt").write_text("one", encoding="utf-8")
    (tmp_path / "new-one.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(ValidationError, match="already exists"):
        preview_batch_rename(tmp_path, prefix="new-")


def test_backup_requires_explicit_confirmation(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    with pytest.raises(ValidationError, match="confirmation"):
        create_backup(source, tmp_path / "backup.zip")


def test_backup_round_trip_integrity_preview(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "notes.txt").write_text("important notes", encoding="utf-8")
    nested = source / "data"
    nested.mkdir()
    (nested / "values.csv").write_text("x\n1\n", encoding="utf-8")
    archive = create_backup(source, tmp_path / "backup.zip", confirm=True)
    preview = preview_backup_restore(archive)
    assert preview.file_count == 2
    assert preview.paths == ("data/values.csv", "notes.txt")


def test_restore_preview_rejects_path_traversal(tmp_path) -> None:
    archive_path = tmp_path / "unsafe.zip"
    manifest = {
        "format_version": 1,
        "files": [{"path": "../outside.txt", "size": 1, "sha256": "x"}],
    }
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("../outside.txt", "x")
        archive.writestr("python-toolkit-backup-manifest.json", json.dumps(manifest))
    with pytest.raises(ValidationError, match="unsafe path"):
        preview_backup_restore(archive_path)


def test_restore_preview_rejects_tampered_content(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "file.txt").write_text("original", encoding="utf-8")
    archive_path = create_backup(source, tmp_path / "backup.zip", confirm=True)
    with zipfile.ZipFile(archive_path, "a") as archive:
        with pytest.warns(UserWarning, match="Duplicate name"):
            archive.writestr("file.txt", "tampered")
    with pytest.raises(ValidationError):
        preview_backup_restore(archive_path)



def test_batch_rename_requires_explicit_confirmation(tmp_path) -> None:
    from python_toolkit.modules.automation import apply_batch_rename

    (tmp_path / "one.txt").write_text("one", encoding="utf-8")
    preview = preview_batch_rename(tmp_path, prefix="new-")
    with pytest.raises(ValidationError, match="explicit confirmation"):
        apply_batch_rename(preview)


def test_batch_rename_apply_moves_files_only_after_confirmation(tmp_path) -> None:
    from python_toolkit.modules.automation import apply_batch_rename

    source = tmp_path / "one.txt"
    source.write_text("one", encoding="utf-8")
    preview = preview_batch_rename(tmp_path, prefix="new-")
    result = apply_batch_rename(preview, confirm=True)
    assert result == (str(tmp_path / "new-one.txt"),)
    assert not source.exists()
    assert (tmp_path / "new-one.txt").read_text(encoding="utf-8") == "one"


def test_batch_rename_apply_rejects_stale_collision(tmp_path) -> None:
    from python_toolkit.modules.automation import apply_batch_rename

    source = tmp_path / "one.txt"
    source.write_text("one", encoding="utf-8")
    preview = preview_batch_rename(tmp_path, prefix="new-")
    (tmp_path / "new-one.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(ValidationError, match="stale"):
        apply_batch_rename(preview, confirm=True)



def test_restore_backup_restores_verified_files(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "notes.txt").write_text("important notes", encoding="utf-8")
    nested = source / "data"
    nested.mkdir()
    (nested / "values.csv").write_text("x\n1\n", encoding="utf-8")
    archive = create_backup(source, tmp_path / "backup.zip", confirm=True)
    destination = tmp_path / "restored"
    destination.mkdir()
    restored = restore_backup(archive, destination, confirm=True)
    assert len(restored) == 2
    assert (destination / "notes.txt").read_text(encoding="utf-8") == "important notes"
    assert (destination / "data" / "values.csv").read_text(encoding="utf-8") == "x\n1\n"


def test_restore_backup_requires_confirmation(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    archive = create_backup(source, tmp_path / "backup.zip", confirm=True)
    destination = tmp_path / "destination"
    destination.mkdir()
    with pytest.raises(ValidationError, match="explicit confirmation"):
        restore_backup(archive, destination)


def test_restore_backup_never_overwrites_existing_files(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "notes.txt").write_text("backup", encoding="utf-8")
    archive = create_backup(source, tmp_path / "backup.zip", confirm=True)
    destination = tmp_path / "destination"
    destination.mkdir()
    existing = destination / "notes.txt"
    existing.write_text("keep", encoding="utf-8")
    with pytest.raises(ValidationError, match="overwrite"):
        restore_backup(archive, destination, confirm=True)
    assert existing.read_text(encoding="utf-8") == "keep"


def test_restore_backup_rolls_back_files_when_later_file_collides(tmp_path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.txt").write_text("A", encoding="utf-8")
    (source / "b.txt").write_text("B", encoding="utf-8")
    archive = create_backup(source, tmp_path / "backup.zip", confirm=True)
    destination = tmp_path / "destination"
    destination.mkdir()
    (destination / "b.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(ValidationError, match="overwrite"):
        restore_backup(archive, destination, confirm=True)
    assert not (destination / "a.txt").exists()
    assert (destination / "b.txt").read_text(encoding="utf-8") == "keep"
