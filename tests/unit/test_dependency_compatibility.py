"""Tests for offline installed dependency compatibility checks."""
import pytest

from python_toolkit.modules.developer.dependency_analysis import (
    check_installed_compatibility, inspect_dependencies,
)


def test_installed_compatibility_checks_python_and_package_versions(tmp_path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.11,<4"\n'
        'dependencies = ["requests>=2,<3"]\n',
        encoding="utf-8",
    )
    monkeypatch.setattr("importlib.metadata.version", lambda _name: "2.32.0")
    report = inspect_dependencies(tmp_path)
    result = check_installed_compatibility(report, python_version="3.12.1")
    assert result.python_compatible is True
    assert result.dependencies[0].compatible is True


def test_installed_compatibility_reports_missing_or_incompatible_packages(tmp_path, monkeypatch):
    from importlib.metadata import PackageNotFoundError

    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["missing-package>=2"]\n',
        encoding="utf-8",
    )
    def missing(_name):
        raise PackageNotFoundError("missing-package")
    monkeypatch.setattr("importlib.metadata.version", missing)
    result = check_installed_compatibility(inspect_dependencies(tmp_path))
    assert result.dependencies[0].compatible is False
    assert "not installed" in result.dependencies[0].reason


def test_compatibility_skips_non_applicable_markers(tmp_path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["platformdirs>=4; sys_platform == \"never\""]\n',
        encoding="utf-8",
    )
    result = check_installed_compatibility(inspect_dependencies(tmp_path))
    assert result.dependencies[0].compatible is None
    assert "does not apply" in result.dependencies[0].reason
