"""Tests for safe, read-only Git repository inspection."""

import shutil
import subprocess

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.git_inspection import inspect_git_repository


pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="Git is unavailable.")


def _repository(path):
    path.mkdir()
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "Toolkit Test"], check=True)
    subprocess.run(
        ["git", "-C", str(path), "config", "user.email", "toolkit@example.invalid"],
        check=True,
    )
    (path / "tracked.txt").write_text("initial\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(path), "add", "tracked.txt"], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "-qm", "initial commit"], check=True)


def test_git_inspection_reports_clean_repository_and_history(tmp_path):
    repository = tmp_path / "repo"
    _repository(repository)
    report = inspect_git_repository(repository)
    assert report.branch
    assert report.is_dirty is False
    assert report.staged_changes == 0
    assert report.unstaged_changes == 0
    assert report.untracked_files == 0
    assert report.recent_commits[0].subject == "initial commit"


def test_git_inspection_reports_staged_unstaged_and_untracked_changes(tmp_path):
    repository = tmp_path / "repo"
    _repository(repository)
    (repository / "tracked.txt").write_text("staged\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repository), "add", "tracked.txt"], check=True)
    (repository / "tracked.txt").write_text("unstaged\n", encoding="utf-8")
    (repository / "new.txt").write_text("new\n", encoding="utf-8")
    report = inspect_git_repository(repository)
    assert report.is_dirty is True
    assert report.staged_changes == 1
    assert report.unstaged_changes == 1
    assert report.untracked_files == 1
    assert "new.txt" in report.changed_paths


def test_git_inspection_accepts_subdirectory_and_resolves_repository_root(tmp_path):
    repository = tmp_path / "repo"
    _repository(repository)
    nested = repository / "src"
    nested.mkdir()
    report = inspect_git_repository(nested)
    assert report.root == str(repository.resolve())


def test_git_inspection_rejects_non_repository_and_invalid_limits(tmp_path):
    with pytest.raises(ValidationError, match="Git inspection failed"):
        inspect_git_repository(tmp_path)
    repository = tmp_path / "repo"
    _repository(repository)
    with pytest.raises(ValidationError, match="max_commits"):
        inspect_git_repository(repository, max_commits=0)


def test_git_inspection_rejects_symlink_root(tmp_path):
    repository = tmp_path / "repo"
    _repository(repository)
    link = tmp_path / "linked"
    try:
        link.symlink_to(repository, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation unavailable.")
    with pytest.raises(ValidationError, match="non-symlink"):
        inspect_git_repository(link)
