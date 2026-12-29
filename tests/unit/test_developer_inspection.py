"""Tests for read-only AST and project structure inspection."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.python_inspection import (
    analyze_project,
    inspect_python_file,
    inspect_python_source,
)


def test_inspect_python_source_reports_structure_without_execution() -> None:
    report = inspect_python_source(
        "import json\nfrom pathlib import Path\n"
        "class Sample:\n    async def run(self):\n        return Path('x')\n"
        "def helper():\n    return json.dumps({})\n"
    )
    assert report.line_count == 7
    assert report.import_count == 2
    assert report.class_names == ("Sample",)
    assert set(report.function_names) == {"run", "helper"}
    assert report.class_count == 1
    assert report.function_count == 2


def test_inspection_never_executes_source() -> None:
    report = inspect_python_source("import os\nos.remove('important-file')\n")
    assert report.imports == ("os",)
    assert report.function_count == 0


def test_syntax_errors_are_reported_as_validation_errors() -> None:
    with pytest.raises(ValidationError, match="syntax error"):
        inspect_python_source("def broken(:\n    pass")


def test_source_size_limit_is_enforced() -> None:
    with pytest.raises(ValidationError, match="1 MB"):
        inspect_python_source(" " * 1_000_001)


def test_file_inspection_rejects_symlink(tmp_path) -> None:
    source = tmp_path / "source.py"
    source.write_text("x = 1\n", encoding="utf-8")
    link = tmp_path / "link.py"
    try:
        link.symlink_to(source)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation unavailable.")
    with pytest.raises(ValidationError, match="symbolic link"):
        inspect_python_file(link)


def test_project_analysis_skips_generated_and_symlink_directories(tmp_path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("print('safe')\n", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "ignored.py").write_text("x = 1\n", encoding="utf-8")
    report = analyze_project(tmp_path)
    assert report.python_files == ("src/app.py",)
    assert report.python_file_count == 1
    assert not report.truncated


def test_project_analysis_respects_file_limit(tmp_path) -> None:
    for name in ("a.py", "b.py", "c.py"):
        (tmp_path / name).write_text("x = 1\n", encoding="utf-8")
    report = analyze_project(tmp_path, max_files=2)
    assert report.python_file_count == 2
    assert report.truncated
