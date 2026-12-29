"""Offline lockfile graph auditing without package installation or code execution.

This module verifies the internal structure of supported lockfiles. It does not
solve version constraints, contact package indexes, or claim reproducibility.
"""
from __future__ import annotations

import json
import re
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from python_toolkit.core.errors import ValidationError

_MAX_LOCK_BYTES = 8_000_000
_MAX_PACKAGES = 50_000
_MAX_EDGES = 250_000
_LOCK_NAMES = ("uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock")
_NAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,198}[A-Za-z0-9])?$")
_VERSION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.!+_-]{0,199}$")


def _canonical_name(value: object) -> str:
    if not isinstance(value, str) or not _NAME.fullmatch(value):
        raise ValidationError("Lockfile contains an invalid package name.")
    return re.sub(r"[-_.]+", "-", value).lower()


def _version(value: object) -> str:
    if not isinstance(value, str) or not _VERSION.fullmatch(value):
        raise ValidationError("Lockfile contains an invalid or missing package version.")
    return value


@dataclass(frozen=True, slots=True)
class LockedPackage:
    name: str
    version: str
    dependencies: tuple[str, ...]
    source: str | None = None


@dataclass(frozen=True, slots=True)
class LockfileAudit:
    lockfile: str
    format: str
    packages: tuple[LockedPackage, ...]
    dependency_edges: int
    unresolved_dependencies: tuple[str, ...]
    duplicate_packages: tuple[str, ...]
    warnings: tuple[str, ...]


def _dependency_names(value: object, format_name: str) -> tuple[str, ...]:
    names: list[str] = []
    if format_name == "poetry":
        if not isinstance(value, dict):
            raise ValidationError("Poetry lock package dependencies must be a table.")
        names = [_canonical_name(name) for name in value]
    elif isinstance(value, list):
        for entry in value:
            if isinstance(entry, str):
                # PDM may encode a dependency as a requirement string.
                match = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)", entry)
                if match is None:
                    raise ValidationError("Lockfile contains an unsupported dependency entry.")
                names.append(_canonical_name(match.group(1)))
            elif isinstance(entry, dict):
                names.append(_canonical_name(entry.get("name")))
            else:
                raise ValidationError("Lockfile contains an unsupported dependency entry.")
    elif value is not None:
        raise ValidationError("Lockfile package dependencies have an invalid shape.")
    return tuple(sorted(set(names)))


def _toml_packages(data: dict[str, Any], format_name: str) -> list[LockedPackage]:
    raw_packages = data.get("package")
    if not isinstance(raw_packages, list):
        raise ValidationError("Lockfile is missing its package array.")
    result: list[LockedPackage] = []
    for raw in raw_packages:
        if not isinstance(raw, dict):
            raise ValidationError("Lockfile contains a malformed package entry.")
        name = _canonical_name(raw.get("name"))
        version = _version(raw.get("version"))
        default_dependencies: object = {} if format_name == "poetry" else []
        dependencies = _dependency_names(
            raw.get("dependencies", default_dependencies), format_name
        )
        source_data = raw.get("source")
        source: str | None = None
        if isinstance(source_data, dict):
            source = str(source_data.get("type") or "custom")
        elif isinstance(source_data, str):
            source = source_data
        result.append(LockedPackage(name, version, dependencies, source))
    return result


def _pipfile_packages(data: dict[str, Any]) -> list[LockedPackage]:
    result: list[LockedPackage] = []
    for section in ("default", "develop"):
        raw_section = data.get(section, {})
        if not isinstance(raw_section, dict):
            raise ValidationError(f"Pipfile.lock section '{section}' must be an object.")
        for raw_name, raw in raw_section.items():
            name = _canonical_name(raw_name)
            if not isinstance(raw, dict):
                raise ValidationError("Pipfile.lock contains a malformed package entry.")
            version_value = raw.get("version")
            if not isinstance(version_value, str) or not version_value.startswith("=="):
                raise ValidationError("Pipfile.lock package versions must use exact == pins.")
            result.append(LockedPackage(name, _version(version_value[2:]), ()))
    return result


def audit_lockfile(project_root: str | Path, lockfile: str | None = None) -> LockfileAudit:
    """Audit one supported lockfile's package inventory and dependency graph."""
    root = Path(project_root).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("Project root must be an existing non-symlink directory.")
    if lockfile is not None and lockfile not in _LOCK_NAMES:
        raise ValidationError("Unsupported lockfile; choose a recognized filename.")
    candidates = [
        name for name in _LOCK_NAMES
        if (root / name).is_file() and not (root / name).is_symlink()
    ]
    if lockfile is None:
        if len(candidates) != 1:
            if not candidates:
                raise ValidationError("No supported lockfile was found.")
            raise ValidationError("Multiple lockfiles found; select one with --lockfile.")
        selected = candidates[0]
    else:
        selected = lockfile
    path = root / selected
    if path.is_symlink() or not path.is_file():
        raise ValidationError("Selected lockfile must be a regular non-symlink file.")
    try:
        if path.stat().st_size > _MAX_LOCK_BYTES:
            raise ValidationError("Lockfile exceeds the 8 MB audit limit.")
        raw_text = path.read_text(encoding="utf-8")
        if selected == "Pipfile.lock":
            data = json.loads(raw_text)
            if not isinstance(data, dict):
                raise ValidationError("Pipfile.lock root must be an object.")
            packages = _pipfile_packages(data)
            format_name = "pipenv"
        else:
            data = tomllib.loads(raw_text)
            format_name = {
                "uv.lock": "uv",
                "poetry.lock": "poetry",
                "pdm.lock": "pdm",
            }[selected]
            packages = _toml_packages(data, format_name)
    except (OSError, UnicodeError, json.JSONDecodeError, tomllib.TOMLDecodeError) as error:
        raise ValidationError(f"Unable to parse {selected}: {error}") from error

    if len(packages) > _MAX_PACKAGES:
        raise ValidationError("Lockfile exceeds the 50,000 package audit limit.")
    edge_count = sum(len(package.dependencies) for package in packages)
    if edge_count > _MAX_EDGES:
        raise ValidationError("Lockfile exceeds the 250,000 dependency-edge audit limit.")
    counts = Counter(package.name for package in packages)
    duplicate_names = sorted(name for name, count in counts.items() if count > 1)
    available = set(counts)
    unresolved = sorted({
        f"{package.name} -> {dependency}"
        for package in packages
        for dependency in package.dependencies
        if dependency not in available
    })
    warnings: list[str] = []
    if duplicate_names:
        warnings.append("Multiple locked versions exist for: " + ", ".join(duplicate_names))
    if unresolved:
        warnings.append("Some dependency edges do not point to a package in this lockfile.")
    if format_name == "pipenv":
        warnings.append(
            "Pipfile.lock records resolved package pins but does not encode "
            "the full dependency graph."
        )
    if not packages:
        warnings.append("The lockfile contains no package entries.")
    return LockfileAudit(
        selected, format_name, tuple(packages), edge_count,
        tuple(unresolved), tuple(duplicate_names), tuple(warnings),
    )
