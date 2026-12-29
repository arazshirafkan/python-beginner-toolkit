"""Read-only dependency inventory and compatibility hints for Python projects.

This module parses project metadata; it never installs, resolves, or executes packages.
It intentionally reports declared constraints rather than claiming to solve dependency graphs.
"""
from __future__ import annotations

import platform
import re
import tomllib
from dataclasses import dataclass
from collections.abc import Mapping
from pathlib import Path
from typing import AbstractSet, cast

from python_toolkit.core.errors import ValidationError

MAX_METADATA_BYTES = 2_000_000
_LOCKFILES = ("uv.lock", "poetry.lock", "Pipfile.lock", "pdm.lock", "conda-lock.yml")
_REQUIREMENT = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[([^]]+)\])?(.*)$")


@dataclass(frozen=True, slots=True)
class DependencyItem:
    name: str
    constraint: str
    source: str
    direct_url: bool = False


@dataclass(frozen=True, slots=True)
class DependencyReport:
    project_root: str
    python_requires: str | None
    dependencies: tuple[DependencyItem, ...]
    optional_groups: tuple[str, ...]
    lockfiles: tuple[str, ...]
    warnings: tuple[str, ...]


def _parse_requirement(value: str, source: str) -> DependencyItem:
    raw = value.strip()
    if not raw or raw.startswith("#"):
        raise ValidationError("Dependency entries must be non-empty requirement strings.")
    if raw.startswith((".", "/", "git+", "https://", "http://")):
        return DependencyItem(raw, "", source, True)
    match = _REQUIREMENT.fullmatch(raw)
    if match is None:
        raise ValidationError(f"Unsupported or invalid dependency declaration: {raw!r}")
    name = match.group(1)
    extras = match.group(2)
    tail = match.group(3)
    if " @ " in tail:
        return DependencyItem(name, tail.strip(), source, True)
    if any(char in tail for char in (";", "\n", "\r")):
        # Markers are retained verbatim; multiline entries are not accepted.
        if "\n" in tail or "\r" in tail:
            raise ValidationError("Dependency declarations must be single-line values.")
    return DependencyItem(name, (f"[{extras}]" if extras else "") + tail.strip(), source)


def _normalize_poetry_constraint(value: str) -> str:
    """Translate common Poetry version syntax into a PEP 440 constraint."""
    raw = value.strip()
    if raw in ("", "*"):
        return ""
    if raw.startswith("^"):
        match = re.fullmatch(r"\^(\d+)(?:\.(\d+))?(?:\.(\d+))?", raw)
        if match is None:
            raise ValidationError("Unsupported Poetry caret constraint.")
        caret_parts = match.groups()
        major, minor, patch = (int(part or 0) for part in caret_parts)
        lower = ".".join(
            str(int(part or 0)) for part in caret_parts if part is not None
        )
        if major > 0 or minor is None:
            upper = f"{major + 1}.0.0"
        elif minor > 0 or patch is None:
            upper = f"0.{minor + 1}.0"
        else:
            upper = f"0.0.{patch + 1}"
        return f">={lower},<{upper}"
    if re.fullmatch(r"\d+(?:\.\d+){0,2}", raw):
        return "==" + raw
    if raw.startswith("~") and not raw.startswith("~="):
        tilde_parts = raw[1:].split(".")
        if not all(part.isdigit() for part in tilde_parts):
            raise ValidationError("Unsupported Poetry tilde constraint.")
        lower = ".".join(tilde_parts)
        if len(tilde_parts) == 1:
            upper = f"{int(tilde_parts[0]) + 1}.0.0"
        else:
            upper = f"{tilde_parts[0]}.{int(tilde_parts[1]) + 1}.0"
        return f">={lower},<{upper}"
    return raw


def inspect_dependencies(project_root: str | Path) -> DependencyReport:
    """Inventory dependencies from pyproject.toml and requirements*.txt files."""
    root = Path(project_root).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("Project root must be an existing non-symlink directory.")
    items: list[DependencyItem] = []
    python_requires: str | None = None
    optional_groups: set[str] = set()
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        if pyproject.is_symlink() or not pyproject.is_file():
            raise ValidationError("pyproject.toml must be a regular non-symlink file.")
        try:
            if pyproject.stat().st_size > MAX_METADATA_BYTES:
                raise ValidationError("pyproject.toml exceeds the 2 MB inspection limit.")
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as error:
            raise ValidationError(f"Unable to parse pyproject.toml: {error}") from error
        project = data.get("project", {})
        if isinstance(project, dict):
            requires = project.get("requires-python")
            python_requires = requires if isinstance(requires, str) else None
            dependencies = project.get("dependencies", [])
            if isinstance(dependencies, list):
                items.extend(
                    _parse_requirement(entry, "pyproject.toml")
                    for entry in dependencies if isinstance(entry, str)
                )
            optional = project.get("optional-dependencies", {})
            if isinstance(optional, dict):
                for group, values in optional.items():
                    optional_groups.add(str(group))
                    if isinstance(values, list):
                        items.extend(
                            _parse_requirement(entry, f"pyproject.toml:{group}")
                            for entry in values if isinstance(entry, str)
                        )
        tool = data.get("tool", {})
        poetry = tool.get("poetry", {}) if isinstance(tool, dict) else {}
        if isinstance(poetry, dict) and not items:
            poetry_dependencies = poetry.get("dependencies", {})
            if isinstance(poetry_dependencies, dict):
                poetry_python = poetry_dependencies.get("python")
                if isinstance(poetry_python, str):
                    python_requires = python_requires or _normalize_poetry_constraint(
                        poetry_python
                    )
            entries = poetry_dependencies.items() if isinstance(poetry_dependencies, dict) else ()
            for name, spec in entries:
                if name.lower() == "python":
                    continue
                extras = ""
                if isinstance(spec, str):
                    constraint = spec
                elif isinstance(spec, dict):
                    version_spec = spec.get("version", "")
                    if not isinstance(version_spec, str):
                        continue
                    constraint = version_spec
                    extra_values = spec.get("extras", [])
                    if isinstance(extra_values, list) and all(
                        isinstance(item, str) for item in extra_values
                    ):
                        extras = "[" + ",".join(extra_values) + "]" if extra_values else ""
                else:
                    continue
                normalized = _normalize_poetry_constraint(constraint)
                items.append(
                    _parse_requirement(
                        f"{name}{extras}{normalized}", "pyproject.toml:poetry"
                    )
                )
    for requirements in sorted(root.glob("requirements*.txt")):
        if requirements.is_symlink() or not requirements.is_file():
            continue
        try:
            if requirements.stat().st_size > MAX_METADATA_BYTES:
                raise ValidationError(f"{requirements.name} exceeds the 2 MB inspection limit.")
            for line in requirements.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or line.startswith(("-r ", "--requirement ")):
                    continue
                items.append(_parse_requirement(line, requirements.name))
        except (OSError, UnicodeError) as error:
            raise ValidationError(f"Unable to read {requirements.name}: {error}") from error
    lockfiles = tuple(
        name for name in _LOCKFILES
        if (root / name).is_file() and not (root / name).is_symlink()
    )
    warnings: list[str] = []
    if not pyproject.exists() and not tuple(root.glob("requirements*.txt")):
        warnings.append("No supported dependency manifest was found.")
    if items and not lockfiles:
        warnings.append(
            "No recognized lockfile was found; declared ranges are not a reproducible resolution."
        )
    if python_requires is None:
        warnings.append("No Python version constraint was declared.")
    names = [item.name.casefold() for item in items]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        warnings.append("Dependencies are declared more than once: " + ", ".join(duplicates))
    return DependencyReport(
        str(root), python_requires, tuple(items), tuple(sorted(optional_groups)),
        lockfiles, tuple(warnings),
    )


@dataclass(frozen=True, slots=True)
class DependencyCompatibility:
    name: str
    declared: str
    installed: str | None
    compatible: bool | None
    reason: str


@dataclass(frozen=True, slots=True)
class CompatibilityReport:
    python_version: str
    python_constraint: str | None
    python_compatible: bool | None
    dependencies: tuple[DependencyCompatibility, ...]


def check_installed_compatibility(
    report: DependencyReport,
    *,
    python_version: str | None = None,
) -> CompatibilityReport:
    """Compare declared constraints with the current interpreter and installed packages.

    This is an offline installed-environment check, not a dependency resolver.
    """
    try:
        from importlib.metadata import PackageNotFoundError, version
        from packaging.markers import default_environment
        from packaging.requirements import InvalidRequirement, Requirement
        from packaging.specifiers import SpecifierSet
        from packaging.version import InvalidVersion, Version
    except ImportError as error:
        raise ValidationError(
            "Installed compatibility checks require the optional 'compat' extra."
        ) from error

    current_python = python_version or platform.python_version()
    python_compatible: bool | None = None
    if report.python_requires:
        try:
            python_compatible = SpecifierSet(report.python_requires).contains(
                Version(current_python), prereleases=True
            )
        except (InvalidVersion, ValueError) as error:
            raise ValidationError("Project Python version constraint is invalid.") from error

    checked: list[DependencyCompatibility] = []
    environment = default_environment()
    for dependency in report.dependencies:
        if dependency.direct_url:
            checked.append(DependencyCompatibility(
                dependency.name, dependency.constraint, None, None,
                "Direct URL or local path dependency was not resolved.",
            ))
            continue
        try:
            requirement = Requirement(dependency.name + dependency.constraint)
        except InvalidRequirement as error:
            raise ValidationError(
                f"Invalid dependency requirement for '{dependency.name}'."
            ) from error
        if requirement.url is not None:
            checked.append(DependencyCompatibility(
                dependency.name, dependency.constraint, None, None,
                "Direct URL dependency was not resolved.",
            ))
            continue
        if requirement.marker is not None and not requirement.marker.evaluate(
            cast(Mapping[str, str | AbstractSet[str]], environment)
        ):
            checked.append(DependencyCompatibility(
                dependency.name, dependency.constraint, None, None,
                "Environment marker does not apply to this interpreter.",
            ))
            continue
        try:
            installed = version(requirement.name)
        except PackageNotFoundError:
            checked.append(DependencyCompatibility(
                dependency.name, dependency.constraint, None, False,
                "Package is not installed in the current environment.",
            ))
            continue
        try:
            installed_version = Version(installed)
        except InvalidVersion as error:
            raise ValidationError(
                f"Installed version for '{dependency.name}' is not valid PEP 440."
            ) from error
        compatible = requirement.specifier.contains(installed_version, prereleases=True)
        checked.append(DependencyCompatibility(
            dependency.name, dependency.constraint, installed, compatible,
            "Installed version satisfies the declared constraint."
            if compatible else "Installed version does not satisfy the declared constraint.",
        ))
    return CompatibilityReport(
        current_python, report.python_requires, python_compatible, tuple(checked)
    )
