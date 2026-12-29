"""Tests for the explicit, binary-only dependency resolution preview."""
import json
import subprocess

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.dependency_resolution import resolve_dependencies


def _project(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "1.0"\n'
        'dependencies = ["httpx>=0.27", "attrs>=23"]\n',
        encoding="utf-8",
    )


def test_requires_explicit_network_opt_in(tmp_path):
    _project(tmp_path)
    with pytest.raises(ValidationError, match="explicit --network"):
        resolve_dependencies(tmp_path)


def test_refuses_direct_url_dependencies(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["demo @ https://example.invalid/demo.whl"]\n',
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="direct URL"):
        resolve_dependencies(tmp_path, allow_network=True)


def test_refuses_requirements_options_and_includes(tmp_path):
    _project(tmp_path)
    (tmp_path / "requirements-extra.txt").write_text(
        "--extra-index-url https://example.invalid/simple\n",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="directives or options"):
        resolve_dependencies(tmp_path, allow_network=True)


def test_runs_pip_dry_run_with_fixed_index_and_binary_only(monkeypatch, tmp_path):
    _project(tmp_path)

    def fake_run(command, **kwargs):
        assert "--dry-run" in command
        assert "--only-binary=:all:" in command
        assert "--isolated" in command
        assert "--no-input" in command
        assert command[command.index("--index-url") + 1] == "https://pypi.org/simple"
        assert kwargs["timeout"] == 60
        report_path = command[command.index("--report") + 1]
        with open(report_path, "w", encoding="utf-8") as handle:
            json.dump({"install": [
                {"metadata": {"name": "httpx", "version": "0.28.1"}, "requested": True},
                {"metadata": {"name": "attrs", "version": "25.1.0"}, "requested": False},
            ]}, handle)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", fake_run)
    report = resolve_dependencies(tmp_path, allow_network=True)
    assert report.network_used is True
    assert report.installed is False
    assert [item.name for item in report.packages] == ["attrs", "httpx"]
    assert report.packages[1].requested is True


def test_reports_resolution_failure_without_exposing_process_output(monkeypatch, tmp_path):
    _project(tmp_path)
    monkeypatch.setattr(
        subprocess, "run",
        lambda command, **kwargs: subprocess.CompletedProcess(command, 1, "", "secret-like output"),
    )
    with pytest.raises(ValidationError, match="no packages were installed"):
        resolve_dependencies(tmp_path, allow_network=True)


def test_rejects_invalid_timeout(tmp_path):
    _project(tmp_path)
    with pytest.raises(ValidationError, match="between 5 and 120"):
        resolve_dependencies(tmp_path, allow_network=True, timeout_seconds=1)
