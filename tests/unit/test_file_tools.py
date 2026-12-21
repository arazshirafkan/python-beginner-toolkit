"""Unit tests for safe filesystem tools."""

from pathlib import Path

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.file_tools.files import (
    FileOperationPreview,
    execute_file_operation,
    find_duplicates,
    find_files,
    inspect_directory,
    inspect_path,
    preview_move,
    preview_rename,
)


def test_inspect_file_and_directory(tmp_path: Path) -> None:
    (tmp_path / "nested").mkdir()
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    (tmp_path / "nested" / "b.bin").write_bytes(b"123")
    info = inspect_path(tmp_path / "a.txt")
    assert info.is_file and info.size_bytes == 5 and info.suffix == ".txt"
    report = inspect_directory(tmp_path)
    assert (report.file_count, report.directory_count, report.total_size_bytes) == (2, 1, 8)


def test_non_recursive_directory_report(tmp_path: Path) -> None:
    (tmp_path / "nested").mkdir()
    (tmp_path / "root.txt").write_text("x", encoding="utf-8")
    (tmp_path / "nested" / "child.txt").write_text("yy", encoding="utf-8")
    report = inspect_directory(tmp_path, recursive=False)
    assert (report.file_count, report.directory_count, report.total_size_bytes) == (1, 1, 1)


def test_find_files_filters_pattern_extension_and_size(tmp_path: Path) -> None:
    (tmp_path / "one.txt").write_text("123", encoding="utf-8")
    (tmp_path / "two.txt").write_text("12345", encoding="utf-8")
    (tmp_path / "three.csv").write_text("12", encoding="utf-8")
    results = find_files(tmp_path, pattern="*.txt", extensions=("TXT",), min_size=3, max_size=4)
    assert [Path(item.path).name for item in results] == ["one.txt"]


def test_find_files_rejects_invalid_size_bounds(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        find_files(tmp_path, min_size=5, max_size=2)


def test_duplicate_detection_uses_content_not_names(tmp_path: Path) -> None:
    (tmp_path / "a.bin").write_bytes(b"same")
    (tmp_path / "b.data").write_bytes(b"same")
    (tmp_path / "c.bin").write_bytes(b"other")
    groups = find_duplicates(tmp_path)
    assert len(groups) == 1
    assert groups[0].size_bytes == 4
    assert len(groups[0].paths) == 2


def test_symlinks_are_not_followed(tmp_path: Path) -> None:
    target = tmp_path / "target.txt"
    target.write_text("secret", encoding="utf-8")
    link = tmp_path / "link.txt"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is unavailable on this runner.")
    assert inspect_path(link).is_symlink
    matches = find_files(tmp_path)
    assert [Path(item.path).name for item in matches] == ["target.txt"]


def test_rename_preview_does_not_mutate_and_requires_confirmation(tmp_path: Path) -> None:
    source = tmp_path / "old.txt"
    source.write_text("data", encoding="utf-8")
    preview = preview_rename(source, "new.txt")
    assert source.exists()
    assert not (tmp_path / "new.txt").exists()
    with pytest.raises(ValidationError, match="confirmation"):
        execute_file_operation(preview)
    assert source.exists()


def test_confirmed_rename_and_move(tmp_path: Path) -> None:
    source = tmp_path / "old.txt"
    source.write_text("payload", encoding="utf-8")
    renamed = preview_rename(source, "renamed.txt")
    renamed_path = Path(execute_file_operation(renamed, confirm=True))
    assert renamed_path.read_text(encoding="utf-8") == "payload"
    destination = tmp_path / "destination"
    destination.mkdir()
    moved = preview_move(renamed_path, destination)
    moved_path = Path(execute_file_operation(moved, confirm=True))
    assert moved_path.parent == destination
    assert moved_path.read_text(encoding="utf-8") == "payload"
    assert not renamed_path.exists()


def test_preview_rejects_existing_destination(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_text("a", encoding="utf-8")
    (tmp_path / "target.txt").write_text("b", encoding="utf-8")
    with pytest.raises(ValidationError, match="already exists"):
        preview_rename(source, "target.txt")


def test_move_rejects_directory_source(tmp_path: Path) -> None:
    source_dir = tmp_path / "folder"
    source_dir.mkdir()
    with pytest.raises(ValidationError):
        preview_move(source_dir, tmp_path)



def test_execution_refuses_destination_created_after_preview(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_text("original", encoding="utf-8")
    preview = preview_rename(source, "target.txt")
    destination = tmp_path / "target.txt"
    destination.write_text("keep me", encoding="utf-8")
    with pytest.raises(ValidationError, match="destination now exists"):
        execute_file_operation(preview, confirm=True)
    assert source.read_text(encoding="utf-8") == "original"
    assert destination.read_text(encoding="utf-8") == "keep me"


def test_execution_rejects_unknown_operation(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_text("data", encoding="utf-8")
    preview = FileOperationPreview("delete", str(source), str(tmp_path / "target.txt"))
    with pytest.raises(ValidationError, match="Unsupported"):
        execute_file_operation(preview, confirm=True)
    assert source.exists()
