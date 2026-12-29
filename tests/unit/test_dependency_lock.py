"""Tests for bounded, offline dependency lockfile auditing."""
import json

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.dependency_lock import audit_lockfile


def test_audits_uv_lock_package_graph(tmp_path):
    (tmp_path / "uv.lock").write_text(
        'version = 1\n'
        '[[package]]\nname = "app"\nversion = "1.0"\n'
        'dependencies = [{ name = "httpx" }]\n'
        '[[package]]\nname = "httpx"\nversion = "0.27.2"\n',
        encoding="utf-8",
    )
    report = audit_lockfile(tmp_path)
    assert report.format == "uv"
    assert len(report.packages) == 2
    assert report.dependency_edges == 1
    assert report.unresolved_dependencies == ()
    assert report.packages[0].dependencies == ("httpx",)


def test_reports_unresolved_poetry_edges_and_duplicate_versions(tmp_path):
    (tmp_path / "poetry.lock").write_text(
        '[[package]]\nname = "Demo_App"\nversion = "1.0"\n'
        '[package.dependencies]\nmissing-lib = "^2.0"\n'
        '[[package]]\nname = "demo-app"\nversion = "2.0"\n',
        encoding="utf-8",
    )
    report = audit_lockfile(tmp_path)
    assert report.duplicate_packages == ("demo-app",)
    assert report.unresolved_dependencies == ("demo-app -> missing-lib",)


def test_requires_explicit_choice_when_multiple_lockfiles_exist(tmp_path):
    (tmp_path / "uv.lock").write_text('version = 1\n', encoding="utf-8")
    (tmp_path / "poetry.lock").write_text('[[package]]\n', encoding="utf-8")
    with pytest.raises(ValidationError, match="Multiple lockfiles"):
        audit_lockfile(tmp_path)
    with pytest.raises(ValidationError, match="package array"):
        audit_lockfile(tmp_path, "uv.lock")


def test_audits_pipfile_exact_pins_and_discloses_graph_limitation(tmp_path):
    (tmp_path / "Pipfile.lock").write_text(
        json.dumps({"default": {"requests": {"version": "==2.32.3"}}, "develop": {}}),
        encoding="utf-8",
    )
    report = audit_lockfile(tmp_path)
    assert report.format == "pipenv"
    assert report.packages[0].version == "2.32.3"
    assert any("does not encode the full dependency graph" in item for item in report.warnings)


def test_rejects_non_exact_pipfile_lock_version(tmp_path):
    (tmp_path / "Pipfile.lock").write_text(
        json.dumps({"default": {"requests": {"version": ">=2.0"}}, "develop": {}}),
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="exact == pins"):
        audit_lockfile(tmp_path)


def test_rejects_symlink_lockfile(tmp_path):
    target = tmp_path / "real.lock"
    target.write_text('version = 1\n[[package]]\nname = "demo"\nversion = "1.0"\n')
    link = tmp_path / "uv.lock"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation unavailable.")
    with pytest.raises(ValidationError, match="No supported lockfile"):
        audit_lockfile(tmp_path)


def test_rejects_malformed_package_names(tmp_path):
    (tmp_path / "uv.lock").write_text(
        'version = 1\\n'
        '[[package]]\\nname = "invalid-"\\nversion = "1.0"\\n',
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="invalid package name"):
        audit_lockfile(tmp_path)
