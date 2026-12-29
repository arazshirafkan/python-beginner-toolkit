"""Read-only Python source and project inspection using the AST module."""

from __future__ import annotations

import ast
import os
from dataclasses import dataclass
from pathlib import Path

from python_toolkit.core.errors import ValidationError

MAX_SOURCE_BYTES = 1_000_000
DEFAULT_MAX_PROJECT_FILES = 1_000
_EXCLUDED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}


@dataclass(frozen=True, slots=True)
class PythonSourceReport:
    filename: str
    line_count: int
    import_count: int
    function_count: int
    class_count: int
    function_names: tuple[str, ...]
    class_names: tuple[str, ...]
    imports: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ProjectStructureReport:
    root: str
    python_file_count: int
    total_source_bytes: int
    directories: tuple[str, ...]
    python_files: tuple[str, ...]
    truncated: bool


def inspect_python_source(source: str, filename: str = "<string>") -> PythonSourceReport:
    """Parse source without importing or executing it and return structural facts."""
    if not isinstance(source, str):
        raise ValidationError("Python source must be text.")
    if len(source.encode("utf-8")) > MAX_SOURCE_BYTES:
        raise ValidationError("Python source exceeds the 1 MB inspection limit.")
    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError as error:
        location = f"line {error.lineno}" if error.lineno is not None else "unknown line"
        raise ValidationError(f"Python syntax error at {location}: {error.msg}") from error

    functions = tuple(
        node.name for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    )
    classes = tuple(node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append("." * node.level + (node.module or ""))
    return PythonSourceReport(
        filename=filename,
        line_count=len(source.splitlines()),
        import_count=len(imports),
        function_count=len(functions),
        class_count=len(classes),
        function_names=functions,
        class_names=classes,
        imports=tuple(sorted(imports)),
    )


def inspect_python_file(path: str | Path) -> PythonSourceReport:
    """Read and inspect one UTF-8 Python file without following a symlink."""
    target = Path(path).expanduser()
    if target.is_symlink():
        raise ValidationError("Python source path must not be a symbolic link.")
    if not target.is_file():
        raise ValidationError("Python source path must be an existing regular file.")
    try:
        size = target.stat().st_size
        if size > MAX_SOURCE_BYTES:
            raise ValidationError("Python source exceeds the 1 MB inspection limit.")
        source = target.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValidationError(f"Unable to read Python source: {error}") from error
    return inspect_python_source(source, str(target))


def analyze_project(
    root: str | Path,
    *,
    max_files: int = DEFAULT_MAX_PROJECT_FILES,
) -> ProjectStructureReport:
    """Summarize Python files under a directory, skipping symlinks and generated trees."""
    if type(max_files) is not int or not 1 <= max_files <= 10_000:
        raise ValidationError("max_files must be an integer between 1 and 10000.")
    target = Path(root).expanduser()
    if target.is_symlink() or not target.is_dir():
        raise ValidationError("Project root must be an existing non-symlink directory.")

    directories: set[str] = set()
    python_files: list[str] = []
    total_bytes = 0
    truncated = False
    root_resolved = target.resolve()
    for current, dirnames, filenames in os.walk(target, followlinks=False):
        current_path = Path(current)
        dirnames[:] = sorted(
            name for name in dirnames
            if name not in _EXCLUDED_DIRS
            and not (current_path / name).is_symlink()
        )
        for name in dirnames:
            relative = (current_path / name).relative_to(target).as_posix()
            directories.add(relative)
        for name in sorted(filenames):
            candidate = current_path / name
            if candidate.suffix != ".py" or candidate.is_symlink():
                continue
            try:
                resolved = candidate.resolve(strict=True)
                resolved.relative_to(root_resolved)
                size = candidate.stat().st_size
            except (OSError, ValueError):
                continue
            if len(python_files) >= max_files:
                truncated = True
                break
            python_files.append(candidate.relative_to(target).as_posix())
            total_bytes += size
        if truncated:
            break

    return ProjectStructureReport(
        root=str(target),
        python_file_count=len(python_files),
        total_source_bytes=total_bytes,
        directories=tuple(sorted(directories)),
        python_files=tuple(python_files),
        truncated=truncated,
    )
