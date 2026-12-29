"""Read-only local Git repository summaries."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from python_toolkit.core.errors import ValidationError

MAX_GIT_TIMEOUT_SECONDS = 10
DEFAULT_MAX_COMMITS = 10


@dataclass(frozen=True, slots=True)
class GitCommitSummary:
    short_sha: str
    subject: str


@dataclass(frozen=True, slots=True)
class GitRepositoryReport:
    root: str
    branch: str
    is_dirty: bool
    staged_changes: int
    unstaged_changes: int
    untracked_files: int
    changed_paths: tuple[str, ...]
    recent_commits: tuple[GitCommitSummary, ...]


def _git(root: Path, *arguments: str) -> str:
    if shutil.which("git") is None:
        raise ValidationError("Git is not installed or is not available on PATH.")
    environment = os.environ.copy()
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    environment["GIT_TERMINAL_PROMPT"] = "0"
    environment["GIT_PAGER"] = "cat"
    environment["PAGER"] = "cat"
    try:
        completed = subprocess.run(
            [
                "git", "--no-optional-locks", "-c", "core.fsmonitor=false",
                "-C", str(root), *arguments,
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=MAX_GIT_TIMEOUT_SECONDS,
            env=environment,
        )
    except subprocess.TimeoutExpired as error:
        raise ValidationError("Git inspection timed out after 10 seconds.") from error
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or "unknown Git error").strip()
        raise ValidationError(f"Git inspection failed: {detail[:500]}") from error
    return completed.stdout


def inspect_git_repository(
    path: str | Path,
    *,
    max_commits: int = DEFAULT_MAX_COMMITS,
) -> GitRepositoryReport:
    """Summarize status and recent history without fetching or changing the repository."""
    if type(max_commits) is not int or not 1 <= max_commits <= 50:
        raise ValidationError("max_commits must be an integer between 1 and 50.")
    target = Path(path).expanduser()
    if target.is_symlink() or not target.is_dir():
        raise ValidationError("Git inspection path must be an existing non-symlink directory.")
    target = target.resolve()
    root_text = _git(target, "rev-parse", "--show-toplevel").strip()
    root = Path(root_text)
    status = _git(root, "status", "--porcelain=v1", "--branch", "--untracked-files=normal")
    lines = status.splitlines()
    branch_line = next((line for line in lines if line.startswith("## ")), "## (unknown)")
    branch = branch_line[3:].split("...", 1)[0].strip() or "(detached HEAD)"
    staged = 0
    unstaged = 0
    untracked = 0
    paths: list[str] = []
    for line in lines:
        if line.startswith("## ") or len(line) < 4:
            continue
        index_status, worktree_status = line[0], line[1]
        if index_status == "?" and worktree_status == "?":
            untracked += 1
        else:
            staged += index_status != " "
            unstaged += worktree_status != " "
        if len(paths) < 200:
            paths.append(line[3:])
    log = _git(root, "log", f"-{max_commits}", "--format=%H%x1f%s")
    commits: list[GitCommitSummary] = []
    for line in log.splitlines():
        sha, separator, subject = line.partition("\x1f")
        if separator:
            commits.append(GitCommitSummary(sha[:12], subject[:200]))
    return GitRepositoryReport(
        root=str(root),
        branch=branch,
        is_dirty=bool(staged or unstaged or untracked),
        staged_changes=staged,
        unstaged_changes=unstaged,
        untracked_files=untracked,
        changed_paths=tuple(paths),
        recent_commits=tuple(commits),
    )
