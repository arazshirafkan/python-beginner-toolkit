"""Tests for read-only dependency inventory."""
import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.dependency_analysis import inspect_dependencies


def test_reads_pep621_dependencies_and_optional_groups(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.11"\n'
        'dependencies = ["requests>=2.31", "pydantic>=2"]\n'
        '[project.optional-dependencies]\ndev = ["pytest>=8"]\n',
        encoding="utf-8",
    )
    report = inspect_dependencies(tmp_path)
    assert report.python_requires == ">=3.11"
    assert [item.name for item in report.dependencies] == ["requests", "pydantic", "pytest"]
    assert report.optional_groups == ("dev",)
    assert any("lockfile" in warning for warning in report.warnings)


def test_reads_requirements_and_detects_duplicate_names(tmp_path):
    (tmp_path / "requirements.txt").write_text("httpx>=0.27\n", encoding="utf-8")
    (tmp_path / "requirements-dev.txt").write_text("httpx<1\n", encoding="utf-8")
    report = inspect_dependencies(tmp_path)
    assert len(report.dependencies) == 2
    assert any("more than once" in warning for warning in report.warnings)


def test_rejects_malformed_toml(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project\n", encoding="utf-8")
    with pytest.raises(ValidationError, match="parse"):
        inspect_dependencies(tmp_path)


def test_rejects_symlink_root(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "link"
    try:
        link.symlink_to(target, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation unavailable.")
    with pytest.raises(ValidationError, match="non-symlink"):
        inspect_dependencies(link)
