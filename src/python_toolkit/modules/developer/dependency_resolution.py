"""Opt-in, binary-only dependency resolution preview using pip's dry-run report.

This module never installs packages. Network resolution is explicit, uses the
public PyPI index only, and refuses direct URLs and local/VCS dependencies.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from python_toolkit.core.errors import ValidationError
import tomllib

from python_toolkit.modules.developer.dependency_analysis import inspect_dependencies

MAX_REPORT_BYTES = 10_000_000
MAX_RESOLVED_PACKAGES = 10_000
_PACKAGE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,199}$")


@dataclass(frozen=True, slots=True)
class ResolvedPackage:
    name: str
    version: str
    requested: bool


@dataclass(frozen=True, slots=True)
class DependencyResolutionReport:
    project_root: str
    package_count: int
    packages: tuple[ResolvedPackage, ...]
    network_used: bool
    installed: bool
    index: str


def _validate_requirement_inputs(root: Path) -> tuple[str, ...]:
    pyproject = root / "pyproject.toml"
    if pyproject.is_file() and not pyproject.is_symlink():
        try:
            if pyproject.stat().st_size > 2_000_000:
                raise ValidationError("pyproject.toml exceeds the 2 MB inspection limit.")
            metadata = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as error:
            raise ValidationError("Unable to parse pyproject.toml for resolution.") from error
        tool = metadata.get("tool", {})
        poetry = tool.get("poetry", {}) if isinstance(tool, dict) else {}
        poetry_dependencies = poetry.get("dependencies", {}) if isinstance(poetry, dict) else {}
        if isinstance(poetry_dependencies, dict):
            for name, spec in poetry_dependencies.items():
                if isinstance(spec, dict) and any(
                    key in spec for key in ("url", "git", "path", "file")
                ):
                    raise ValidationError(
                        f"Resolver preview refuses Poetry URL/VCS/local dependency '{name}'."
                    )
    inventory = inspect_dependencies(root)
    if not inventory.dependencies:
        raise ValidationError("No supported dependencies were found to resolve.")
    if any(item.direct_url for item in inventory.dependencies):
        raise ValidationError(
            "Resolver preview refuses direct URL, VCS, and local-path dependencies."
        )
    for requirements in root.glob("requirements*.txt"):
        if requirements.is_symlink() or not requirements.is_file():
            raise ValidationError("Requirements files must be regular non-symlink files.")
        try:
            if requirements.stat().st_size > 2_000_000:
                raise ValidationError("Requirements file exceeds the 2 MB limit.")
            lines = requirements.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as error:
            raise ValidationError(f"Unable to read requirements file: {error}") from error
        for line in lines:
            value = line.strip()
            if value and not value.startswith("#") and value.startswith("-"):
                raise ValidationError(
                    "Resolver preview does not accept requirements directives or options."
                )
    try:
        from packaging.requirements import InvalidRequirement, Requirement
    except ImportError as error:
        raise ValidationError(
            "Resolver preview requires the optional 'compat' extra."
        ) from error
    values: list[str] = []
    for item in inventory.dependencies:
        try:
            requirement = Requirement(item.name + item.constraint)
        except InvalidRequirement as error:
            raise ValidationError(
                f"Invalid dependency declaration for '{item.name}'."
            ) from error
        if requirement.url is not None:
            raise ValidationError("Direct URL dependencies are not supported.")
        values.append(str(requirement))
    return tuple(values)


def resolve_dependencies(
    project_root: str | Path,
    *,
    allow_network: bool = False,
    timeout_seconds: int = 60,
) -> DependencyResolutionReport:
    """Resolve dependency candidates with pip --dry-run; never install packages."""
    if not allow_network:
        raise ValidationError(
            "Network access is disabled by default; pass the explicit --network option."
        )
    if not isinstance(timeout_seconds, int) or not 5 <= timeout_seconds <= 120:
        raise ValidationError("Resolver timeout must be between 5 and 120 seconds.")
    root = Path(project_root).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("Project root must be an existing non-symlink directory.")
    requirements = _validate_requirement_inputs(root)
    with tempfile.TemporaryDirectory(prefix="python-toolkit-resolve-") as temp_dir:
        report_path = Path(temp_dir) / "pip-report.json"
        command = [
            sys.executable, "-m", "pip", "install", "--dry-run",
            "--report", str(report_path), "--only-binary=:all:",
            "--isolated", "--no-input", "--disable-pip-version-check",
            "--no-cache-dir", "--index-url", "https://pypi.org/simple",
            "--timeout", "15", "--retries", "1",
        ]
        command.extend(requirements)
        allowed_environment = {
            key: value for key, value in os.environ.items()
            if key in {"PATH", "SYSTEMROOT", "WINDIR", "HOME", "USERPROFILE", "TMP", "TEMP"}
        }
        try:
            completed = subprocess.run(
                command, cwd=root, env=allowed_environment,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=timeout_seconds, check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise ValidationError("Dependency resolution timed out; no packages were installed.") from error
        except OSError as error:
            raise ValidationError("Unable to start the pip resolver.") from error
        if completed.returncode != 0:
            raise ValidationError(
                "Dependency resolution failed. Check supported version constraints and "
                "binary-wheel availability; no packages were installed."
            )
        try:
            if report_path.is_symlink() or report_path.stat().st_size > MAX_REPORT_BYTES:
                raise ValidationError("Resolver report is missing or exceeds the 10 MB limit.")
            report_data: Any = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise ValidationError("pip returned an invalid resolution report.") from error
    install = report_data.get("install") if isinstance(report_data, dict) else None
    if not isinstance(install, list) or len(install) > MAX_RESOLVED_PACKAGES:
        raise ValidationError("Resolver report has an invalid or oversized package list.")
    packages: list[ResolvedPackage] = []
    seen: set[str] = set()
    for entry in install:
        if not isinstance(entry, dict):
            raise ValidationError("Resolver report contains an invalid package entry.")
        metadata = entry.get("metadata")
        if not isinstance(metadata, dict):
            raise ValidationError("Resolver report contains missing package metadata.")
        name, version = metadata.get("name"), metadata.get("version")
        if (
            not isinstance(name, str) or not _PACKAGE_NAME.fullmatch(name)
            or not isinstance(version, str) or not version or len(version) > 200
        ):
            raise ValidationError("Resolver report contains invalid package identity data.")
        normalized = re.sub(r"[-_.]+", "-", name).lower()
        if normalized in seen:
            raise ValidationError("Resolver report contains duplicate normalized packages.")
        seen.add(normalized)
        packages.append(ResolvedPackage(
            name, version, entry.get("requested") is True
        ))
    packages.sort(key=lambda item: item.name.casefold())
    return DependencyResolutionReport(
        str(root), len(packages), tuple(packages), True, False, "https://pypi.org/simple"
    )
