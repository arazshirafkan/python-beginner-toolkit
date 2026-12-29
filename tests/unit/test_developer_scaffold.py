"""Tests for preview-first Python project scaffolding."""
from dataclasses import replace
import pytest
from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.project_scaffold import (
    create_project_scaffold,
    preview_project_scaffold,
)

def test_scaffold_preview_does_not_create_files(tmp_path):
    target = tmp_path / "sample-app"
    preview = preview_project_scaffold(target, template="cli")
    assert preview.target == str(target)
    assert "src/sample_app/__main__.py" in preview.files
    assert not target.exists()

def test_scaffold_requires_confirmation_and_creates_expected_files(tmp_path):
    target = tmp_path / "sample"
    preview = preview_project_scaffold(target, template="package")
    with pytest.raises(ValidationError, match="confirmation"):
        create_project_scaffold(preview)
    created = create_project_scaffold(preview, confirm=True)
    assert len(created) == 4
    assert (target / "src" / "sample" / "__init__.py").is_file()
    assert (target / "tests" / "test_smoke.py").is_file()

def test_scaffold_never_overwrites_existing_target(tmp_path):
    target = tmp_path / "existing"
    target.mkdir()
    with pytest.raises(ValidationError, match="already exists"):
        preview_project_scaffold(target)

def test_scaffold_rejects_modified_or_stale_preview(tmp_path):
    target = tmp_path / "sample"
    preview = preview_project_scaffold(target)
    altered = replace(preview, files=("README.md",))
    with pytest.raises(ValidationError, match="stale"):
        create_project_scaffold(altered, confirm=True)

def test_scaffold_script_template_creates_one_entry_point(tmp_path):
    target = tmp_path / "simple"
    preview = preview_project_scaffold(target, template="script")
    created = create_project_scaffold(preview, confirm=True)
    assert created == (str(target / "README.md"), str(target / "main.py"))
