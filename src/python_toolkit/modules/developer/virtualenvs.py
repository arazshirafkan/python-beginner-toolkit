"""Read-only discovery of Python virtual environments."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from python_toolkit.core.errors import ValidationError

_MAX_DIRECTORIES = 10_000
_EXCLUDED = {".git", "node_modules", "__pycache__", "dist", "build"}


@dataclass(frozen=True, slots=True)
class VirtualEnvironmentInfo:
    path: str
    python_home: str | None
    version: str | None


def find_virtual_environments(
    root: str | Path,
    *,
    max_depth: int = 6,
    max_directories: int = _MAX_DIRECTORIES,
) -> tuple[VirtualEnvironmentInfo, ...]:
    """Find pyvenv.cfg files without following symlinks or modifying environments."""
    if type(max_depth) is not int or not 0 <= max_depth <= 20:
        raise ValidationError("max_depth must be between 0 and 20.")
    if type(max_directories) is not int or not 1 <= max_directories <= _MAX_DIRECTORIES:
        raise ValidationError(f"max_directories must be between 1 and {_MAX_DIRECTORIES}.")
    target = Path(root).expanduser()
    if target.is_symlink() or not target.is_dir():
        raise ValidationError("Search root must be an existing non-symlink directory.")
    results: list[VirtualEnvironmentInfo] = []
    visited = 0
    for current, dirnames, _ in os.walk(target, followlinks=False):
        current_path = Path(current)
        try:
            depth = len(current_path.relative_to(target).parts)
        except ValueError:
            dirnames[:] = []
            continue
        if depth >= max_depth:
            dirnames[:] = []
        dirnames[:] = sorted(
            name for name in dirnames
            if name not in _EXCLUDED and not (current_path / name).is_symlink()
        )
        visited += 1
        if visited > max_directories:
            raise ValidationError("Virtual environment scan exceeded its directory limit.")
        config = current_path / "pyvenv.cfg"
        if config.is_file() and not config.is_symlink():
            values: dict[str, str] = {}
            try:
                for line in config.read_text(encoding="utf-8").splitlines():
                    key, separator, value = line.partition("=")
                    if separator:
                        values[key.strip().casefold()] = value.strip()
            except (OSError, UnicodeError) as error:
                raise ValidationError(
                    f"Unable to read virtual environment metadata: {error}"
                ) from error
            results.append(
                VirtualEnvironmentInfo(
                    path=str(current_path),
                    python_home=values.get("home"),
                    version=values.get("version"),
                )
            )
            dirnames[:] = []
    return tuple(sorted(results, key=lambda item: item.path.casefold()))
