"""CLI integration tests for the File Toolkit."""

from pathlib import Path

import pytest

from python_toolkit.cli.app import main


def test_file_inspect_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "sample.txt").write_text("hello", encoding="utf-8")
    assert main(["file", "inspect", str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert "Files: 1" in output
    assert "Total bytes: 5" in output


def test_file_search_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "one.txt").write_text("abc", encoding="utf-8")
    (tmp_path / "two.csv").write_text("x", encoding="utf-8")
    assert main(["file", "search", str(tmp_path), "--extension", "txt"]) == 0
    output = capsys.readouterr().out
    assert "one.txt" in output
    assert "two.csv" not in output
    assert "Matches: 1" in output


def test_file_duplicates_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "a").write_bytes(b"identical")
    (tmp_path / "b").write_bytes(b"identical")
    assert main(["file", "duplicates", str(tmp_path)]) == 0
    assert "SHA-256:" in capsys.readouterr().out


def test_rename_preview_is_read_only(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "before.txt"
    source.write_text("data", encoding="utf-8")
    assert main(["file", "rename-preview", str(source), "after.txt"]) == 0
    output = capsys.readouterr().out
    assert "PREVIEW rename:" in output
    assert source.exists()
    assert not (tmp_path / "after.txt").exists()


def test_rename_requires_confirm_flag(tmp_path: Path) -> None:
    source = tmp_path / "before.txt"
    source.write_text("data", encoding="utf-8")
    with pytest.raises(SystemExit) as result:
        main(["file", "rename", str(source), "after.txt"])
    assert result.value.code == 2
    assert source.exists()


def test_confirmed_rename_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "before.txt"
    source.write_text("data", encoding="utf-8")
    assert main(["file", "rename", str(source), "after.txt", "--confirm"]) == 0
    assert "Completed:" in capsys.readouterr().out
    assert not source.exists()
    assert (tmp_path / "after.txt").read_text(encoding="utf-8") == "data"
