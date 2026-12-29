"""Preview-first Python project scaffolding with fixed templates."""
from __future__ import annotations
import keyword
import re
from dataclasses import dataclass
from pathlib import Path
from python_toolkit.core.errors import ValidationError

TEMPLATES = ("script", "package", "cli")

@dataclass(frozen=True, slots=True)
class ProjectScaffoldPreview:
    target: str
    template: str
    files: tuple[str, ...]

def _module_name(directory_name: str) -> str:
    name = re.sub(r"[^A-Za-z0-9_]+", "_", directory_name).strip("_").lower() or "my_project"
    if name[0].isdigit() or keyword.iskeyword(name):
        return f"project_{name}"
    return name

def _template_files(template: str, module: str) -> dict[str, str]:
    if template == "script":
        return {
            "README.md": "# Python script project\n\nRun python main.py.\n",
            "main.py": (
                'def main() -> int:\n'
                '    print("Hello, Python!")\n'
                '    return 0\n\n\n'
                'if __name__ == "__main__":\n'
                '    raise SystemExit(main())\n'
            ),
        }
    if template not in {"package", "cli"}:
        raise ValidationError(f"Unknown project template '{template}'.")
    files = {
        "README.md": (
            f"# {module}\n\n"
            "A small Python project. Install with python -m pip install -e .\n"
        ),
        "pyproject.toml": (
            "[build-system]\nrequires = [\"setuptools>=68\"]\n"
            "build-backend = \"setuptools.build_meta\"\n\n"
            "[project]\n"
            f'name = "{module.replace("_", "-")}"\n'
            'version = "0.1.0"\n'
            'description = "A Python project."\n'
            'requires-python = ">=3.11"\n\n'
            "[project.optional-dependencies]\n"
            'dev = ["pytest>=8.3"]\n\n'
            "[tool.setuptools.packages.find]\nwhere = [\"src\"]\n"
        ),
        f"src/{module}/__init__.py": '"""Project package."""\n\n__version__ = "0.1.0"\n',
        "tests/test_smoke.py": (
            f"from {module} import __version__\n\n\n"
            "def test_package_has_a_version():\n"
            '    assert __version__ == "0.1.0"\n'
        ),
    }
    if template == "cli":
        files[f"src/{module}/cli.py"] = (
            '"""Command-line entry point."""\n\n'
            "def main() -> int:\n"
            '    print("Hello from the generated CLI project!")\n'
            "    return 0\n"
        )
        files[f"src/{module}/__main__.py"] = (
            "from .cli import main\n\nraise SystemExit(main())\n"
        )
        files["pyproject.toml"] += (
            "\n[project.scripts]\n"
            f'{module.replace("_", "-")} = "{module}.cli:main"\n'
        )
    return files

def preview_project_scaffold(
    target: str | Path, *, template: str = "package"
) -> ProjectScaffoldPreview:
    """Describe a fixed project template without writing to disk."""
    if template not in TEMPLATES:
        raise ValidationError(f"Template must be one of: {', '.join(TEMPLATES)}.")
    requested = Path(target).expanduser()
    if requested.name in {"", ".", ".."}:
        raise ValidationError("Project target must have a valid directory name.")
    parent = requested.parent
    if parent.is_symlink() or not parent.is_dir():
        raise ValidationError("Project parent must be an existing non-symlink directory.")
    resolved_target = parent.resolve() / requested.name
    if resolved_target.exists() or resolved_target.is_symlink():
        raise ValidationError("Project target already exists; scaffolding never overwrites.")
    files = _template_files(template, _module_name(resolved_target.name))
    return ProjectScaffoldPreview(str(resolved_target), template, tuple(sorted(files)))

def create_project_scaffold(
    preview: ProjectScaffoldPreview, *, confirm: bool = False
) -> tuple[str, ...]:
    """Create a reviewed project template, refusing every overwrite."""
    if not confirm:
        raise ValidationError("Project scaffolding requires explicit confirmation.")
    if not isinstance(preview, ProjectScaffoldPreview):
        raise ValidationError("A valid project scaffold preview is required.")
    current = preview_project_scaffold(preview.target, template=preview.template)
    if current != preview:
        raise ValidationError("Project scaffold preview is stale or has been modified.")
    target = Path(current.target)
    files = _template_files(current.template, _module_name(target.name))
    created_files: list[Path] = []
    created_directories: list[Path] = []
    try:
        target.mkdir()
        created_directories.append(target)
        for relative_name, content in sorted(files.items()):
            destination = target.joinpath(*Path(relative_name).parts)
            missing: list[Path] = []
            parent = destination.parent
            while parent != target and not parent.exists():
                missing.append(parent)
                parent = parent.parent
            for directory in reversed(missing):
                directory.mkdir()
                created_directories.append(directory)
            if destination.exists() or destination.is_symlink():
                raise ValidationError(f"Scaffold path appeared during creation: {relative_name}")
            with destination.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
            created_files.append(destination)
        return tuple(str(target / name) for name in sorted(files))
    except (OSError, UnicodeError, ValidationError) as error:
        rollback_errors: list[str] = []
        for path in reversed(created_files):
            try:
                path.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        for path in reversed(created_directories):
            try:
                path.rmdir()
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if rollback_errors:
            raise ValidationError(
                "Scaffolding failed and rollback was incomplete: " + "; ".join(rollback_errors)
            ) from error
        raise ValidationError(
            f"Unable to create project scaffold; changes were rolled back: {error}"
        ) from error
