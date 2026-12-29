"""Tests for Poetry metadata normalization."""
from python_toolkit.modules.developer.dependency_analysis import inspect_dependencies


def test_poetry_caret_and_tilde_constraints_are_normalized(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[tool.poetry.dependencies]\n'
        'python = "^3.11"\n'
        'requests = { version = "^2.31.0", optional = true }\n'
        'rich = "~13.7"\n',
        encoding="utf-8",
    )
    report = inspect_dependencies(tmp_path)
    assert report.python_requires == ">=3.11,<4.0.0"
    constraints = {item.name: item.constraint for item in report.dependencies}
    assert constraints["requests"] == ">=2.31.0,<3.0.0"
    assert constraints["rich"] == ">=13.7,<13.8.0"
