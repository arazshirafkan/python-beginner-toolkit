"""Read-only GitHub repository inspection through the official gh CLI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from python_toolkit.core.errors import ValidationError

GH_TIMEOUT_SECONDS = 15


@dataclass(frozen=True, slots=True)
class GitHubRepositoryReport:
    name_with_owner: str
    url: str
    description: str
    is_private: bool
    default_branch: str


def inspect_github_repository(path: str | Path) -> GitHubRepositoryReport:
    """Read GitHub repository metadata via gh; never accepts arbitrary CLI arguments."""
    target = Path(path).expanduser()
    if target.is_symlink() or not target.is_dir():
        raise ValidationError("GitHub inspection path must be an existing non-symlink directory.")
    executable = shutil.which("gh")
    if executable is None:
        raise ValidationError(
            "GitHub CLI (gh) is not installed. Install it and authenticate with 'gh auth login'."
        )
    environment = os.environ.copy()
    environment["GH_PAGER"] = "cat"
    environment["GH_PROMPT_DISABLED"] = "1"
    try:
        completed = subprocess.run(
            [
                executable,
                "repo",
                "view",
                "--json",
                "nameWithOwner,url,description,isPrivate,defaultBranchRef",
            ],
            cwd=target.resolve(),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=GH_TIMEOUT_SECONDS,
            env=environment,
        )
        payload: Any = json.loads(completed.stdout)
    except subprocess.TimeoutExpired as error:
        raise ValidationError("GitHub inspection timed out after 15 seconds.") from error
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or "unknown GitHub CLI error").strip()
        raise ValidationError(f"GitHub inspection failed: {detail[:500]}") from error
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValidationError(f"Unable to read GitHub repository metadata: {error}") from error
    if not isinstance(payload, dict):
        raise ValidationError("GitHub CLI returned an invalid repository response.")
    branch = payload.get("defaultBranchRef")
    if not isinstance(branch, dict):
        branch_name = ""
    else:
        branch_name = branch.get("name", "")
    name = payload.get("nameWithOwner")
    url = payload.get("url")
    description = payload.get("description") or ""
    is_private = payload.get("isPrivate")
    if (
        not isinstance(name, str)
        or not name
        or not isinstance(url, str)
        or not url.startswith("https://github.com/")
        or not isinstance(description, str)
        or type(is_private) is not bool
        or not isinstance(branch_name, str)
    ):
        raise ValidationError("GitHub CLI returned incomplete or unexpected repository metadata.")
    return GitHubRepositoryReport(name, url, description[:1_000], is_private, branch_name)
