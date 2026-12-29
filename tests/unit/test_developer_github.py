"""Tests for read-only GitHub CLI repository inspection."""

import subprocess

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.github_inspection import inspect_github_repository


def test_github_inspection_parses_repository_metadata(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.shutil.which",
        lambda name: "/usr/bin/gh" if name == "gh" else None,
    )
    completed = subprocess.CompletedProcess(
        args=["gh"], returncode=0,
        stdout=(
            '{"nameWithOwner":"owner/repo","url":"https://github.com/owner/repo",'
            '"description":"A toolkit","isPrivate":false,'
            '"defaultBranchRef":{"name":"main"}}'
        ),
        stderr="",
    )
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.subprocess.run",
        lambda *args, **kwargs: completed,
    )
    report = inspect_github_repository(tmp_path)
    assert report.name_with_owner == "owner/repo"
    assert report.default_branch == "main"
    assert report.is_private is False


def test_github_inspection_requires_gh_cli(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.shutil.which",
        lambda _name: None,
    )
    with pytest.raises(ValidationError, match="not installed"):
        inspect_github_repository(tmp_path)


def test_github_inspection_reports_auth_or_network_errors(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.shutil.which",
        lambda _name: "/usr/bin/gh",
    )
    def fail(*args, **kwargs):
        raise subprocess.CalledProcessError(1, ["gh"], stderr="not logged in")
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.subprocess.run", fail
    )
    with pytest.raises(ValidationError, match="not logged in"):
        inspect_github_repository(tmp_path)


def test_github_inspection_rejects_non_https_or_incomplete_metadata(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.shutil.which",
        lambda _name: "/usr/bin/gh",
    )
    completed = subprocess.CompletedProcess(
        args=["gh"], returncode=0,
        stdout='{"nameWithOwner":"owner/repo","url":"http://example.invalid",'
               '"description":"","isPrivate":false,"defaultBranchRef":{"name":"main"}}',
        stderr="",
    )
    monkeypatch.setattr(
        "python_toolkit.modules.developer.github_inspection.subprocess.run",
        lambda *args, **kwargs: completed,
    )
    with pytest.raises(ValidationError, match="incomplete"):
        inspect_github_repository(tmp_path)
