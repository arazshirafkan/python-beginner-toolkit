"""Safe local automation primitives: due schedules, folder snapshots, and fixed pipelines.

No daemon is installed, no arbitrary command is run, and folder watching is polling-based.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path, PurePosixPath

from python_toolkit.core.errors import ValidationError

MAX_WATCH_FILES = 5_000
MAX_WATCH_BYTES = 500_000_000
MAX_PIPELINE_FILE_BYTES = 50_000_000
MAX_PIPELINE_STEPS = 20
_ALLOWED_STEP_TYPES = frozenset({"file-hash", "csv-profile", "python-inspect"})


@dataclass(frozen=True, slots=True)
class Schedule:
    schedule_id: str
    interval_seconds: int
    next_run_at: str
    enabled: bool = True


@dataclass(frozen=True, slots=True)
class WatchEntry:
    relative_path: str
    size: int
    modified_ns: int
    sha256: str


@dataclass(frozen=True, slots=True)
class WatchSnapshot:
    root: str
    entries: tuple[WatchEntry, ...]
    truncated: bool


@dataclass(frozen=True, slots=True)
class WatchEvent:
    kind: str
    relative_path: str
    previous_sha256: str | None
    current_sha256: str | None


@dataclass(frozen=True, slots=True)
class PipelineStep:
    step_type: str
    path: str


@dataclass(frozen=True, slots=True)
class PipelineReport:
    completed_steps: int
    results: tuple[tuple[str, str], ...]


def next_schedule(schedule: Schedule, *, now: datetime | None = None) -> Schedule:
    """Advance a bounded interval schedule from its previous due time, avoiding drift."""
    if not schedule.schedule_id.strip() or len(schedule.schedule_id) > 80:
        raise ValidationError("Schedule ID must contain 1-80 characters.")
    if (
        type(schedule.interval_seconds) is not int
        or not 60 <= schedule.interval_seconds <= 31_536_000
    ):
        raise ValidationError("Schedule interval must be between 60 seconds and one year.")
    try:
        due = datetime.fromisoformat(schedule.next_run_at)
    except ValueError as error:
        raise ValidationError("Schedule time must be an ISO-8601 timestamp.") from error
    if due.tzinfo is None:
        raise ValidationError("Schedule time must include a timezone.")
    current = now or datetime.now(UTC)
    if current.tzinfo is None:
        raise ValidationError("Schedule clock must include a timezone.")
    due = due.astimezone(UTC)
    current = current.astimezone(UTC)
    if type(schedule.enabled) is not bool:
        raise ValidationError("Schedule enabled flag must be a boolean.")
    if not schedule.enabled:
        return schedule
    interval = timedelta(seconds=schedule.interval_seconds)
    if due <= current:
        elapsed = (current - due).total_seconds()
        steps = int(elapsed // schedule.interval_seconds) + 1
        due += interval * steps
    return Schedule(
        schedule.schedule_id, schedule.interval_seconds, due.isoformat(), schedule.enabled
    )


def snapshot_folder(root: str | Path, *, max_files: int = MAX_WATCH_FILES) -> WatchSnapshot:
    """Create a bounded, symlink-free folder snapshot using file content hashes."""
    target = Path(root).expanduser()
    if target.is_symlink() or not target.is_dir():
        raise ValidationError("Watch root must be an existing non-symlink directory.")
    if type(max_files) is not int or not 1 <= max_files <= MAX_WATCH_FILES:
        raise ValidationError(f"max_files must be between 1 and {MAX_WATCH_FILES}.")
    entries: list[WatchEntry] = []
    total_bytes = 0
    truncated = False
    for path in sorted(target.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if len(entries) >= max_files:
            truncated = True
            break
        try:
            resolved = path.resolve(strict=True)
            resolved.relative_to(target.resolve())
            stat = path.stat()
            total_bytes += stat.st_size
            if total_bytes > MAX_WATCH_BYTES:
                raise ValidationError("Watched folder exceeds the 500 MB snapshot limit.")
            digest = hashlib.sha256()
            read_bytes = 0
            with path.open("rb") as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    read_bytes += len(chunk)
                    if read_bytes > MAX_WATCH_BYTES:
                        raise ValidationError("A watched file exceeded the snapshot size limit.")
                    digest.update(chunk)
        except (OSError, ValueError) as error:
            raise ValidationError(
                f"Unable to snapshot watched file '{path.name}': {error}"
            ) from error
        entries.append(
            WatchEntry(
                path.relative_to(target).as_posix(), stat.st_size,
                stat.st_mtime_ns, digest.hexdigest(),
            )
        )
    return WatchSnapshot(str(target), tuple(entries), truncated)


def compare_snapshots(previous: WatchSnapshot, current: WatchSnapshot) -> tuple[WatchEvent, ...]:
    """Report created, changed, and deleted files between two snapshots."""
    if Path(previous.root).resolve() != Path(current.root).resolve():
        raise ValidationError("Folder snapshots must refer to the same root.")
    if previous.truncated or current.truncated:
        raise ValidationError("Cannot compare truncated folder snapshots reliably.")
    old = {item.relative_path: item for item in previous.entries}
    new = {item.relative_path: item for item in current.entries}
    events: list[WatchEvent] = []
    for name in sorted(new.keys() - old.keys()):
        events.append(WatchEvent("created", name, None, new[name].sha256))
    for name in sorted(old.keys() & new.keys()):
        if old[name].sha256 != new[name].sha256:
            events.append(WatchEvent("modified", name, old[name].sha256, new[name].sha256))
    for name in sorted(old.keys() - new.keys()):
        events.append(WatchEvent("deleted", name, old[name].sha256, None))
    return tuple(events)


def run_pipeline(steps: tuple[PipelineStep, ...]) -> PipelineReport:
    """Run only the built-in, read-only inspection steps in a fixed sequence."""
    if not steps or len(steps) > MAX_PIPELINE_STEPS:
        raise ValidationError(f"Pipeline must contain 1-{MAX_PIPELINE_STEPS} steps.")
    results: list[tuple[str, str]] = []
    for step in steps:
        if step.step_type not in _ALLOWED_STEP_TYPES:
            raise ValidationError(f"Unsupported pipeline step '{step.step_type}'.")
        path = Path(step.path).expanduser()
        if path.is_symlink() or not path.is_file():
            raise ValidationError(f"Pipeline input must be an existing regular file: {step.path}")
        if path.stat().st_size > MAX_PIPELINE_FILE_BYTES:
            raise ValidationError("Pipeline input exceeds the 50 MB file-size limit.")
        if step.step_type == "file-hash":
            digest = hashlib.sha256()
            with path.open("rb") as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(chunk)
            value = digest.hexdigest()
        elif step.step_type == "csv-profile":
            from python_toolkit.modules.automation.automation import profile_csv
            csv_report = profile_csv(path)
            value = f"{csv_report.row_count} rows; {len(csv_report.columns)} columns"
        else:
            from python_toolkit.modules.developer.python_inspection import inspect_python_file
            python_report = inspect_python_file(path)
            value = (
                f"{python_report.function_count} functions; "
                f"{python_report.class_count} classes"
            )
        results.append((step.step_type, value))
    return PipelineReport(len(results), tuple(results))



class WatchStateStore:
    """Persist polling snapshots atomically so a watcher can resume after restart."""

    MAX_STATE_BYTES = 2_000_000

    def __init__(self, state_file: str | Path) -> None:
        self.path = Path(state_file).expanduser()
        if self.path.is_symlink():
            raise ValidationError("Watch state path must not be a symbolic link.")
        if self.path.parent.is_symlink():
            raise ValidationError("Watch state directory must not be a symbolic link.")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self, *, expected_root: str | Path | None = None) -> WatchSnapshot | None:
        """Load a bounded, validated snapshot; return None when no state exists yet."""
        if self.path.is_symlink():
            raise ValidationError("Watch state path must not be a symbolic link.")
        if not self.path.exists():
            return None
        if not self.path.is_file() or self.path.stat().st_size > self.MAX_STATE_BYTES:
            raise ValidationError("Watch state must be a regular file no larger than 2 MB.")
        try:
            raw = self.path.read_text(encoding="utf-8")
            payload = json.loads(raw)
        except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as error:
            raise ValidationError("Watch state file is not valid UTF-8 JSON.") from error
        if (
            not isinstance(payload, dict)
            or set(payload) != {"schema_version", "root", "entries", "truncated"}
            or type(payload["schema_version"]) is not int
            or payload["schema_version"] != 1
            or not isinstance(payload["root"], str)
            or not payload["root"]
            or type(payload["truncated"]) is not bool
            or payload["truncated"]
            or not isinstance(payload["entries"], list)
            or len(payload["entries"]) > MAX_WATCH_FILES
        ):
            raise ValidationError("Watch state schema or bounds are invalid.")
        entries: list[WatchEntry] = []
        seen: set[str] = set()
        for item in payload["entries"]:
            if not isinstance(item, dict) or set(item) != {
                "relative_path", "size", "modified_ns", "sha256"
            }:
                raise ValidationError("Watch state contains an invalid entry.")
            relative = item["relative_path"]
            size = item["size"]
            modified_ns = item["modified_ns"]
            digest = item["sha256"]
            path = PurePosixPath(relative) if isinstance(relative, str) else PurePosixPath(".")
            if (
                not isinstance(relative, str)
                or not relative
                or relative in {".", ".."}
                or str(path) != relative
                or "\\" in relative
                or "\x00" in relative
                or path.is_absolute()
                or any(part in {"", ".", ".."} for part in path.parts)
                or relative in seen
                or type(size) is not int
                or not 0 <= size <= MAX_WATCH_BYTES
                or type(modified_ns) is not int
                or modified_ns < 0
                or not isinstance(digest, str)
                or len(digest) != 64
                or any(character not in "0123456789abcdef" for character in digest)
            ):
                raise ValidationError("Watch state entry is outside allowed bounds.")
            seen.add(relative)
            entries.append(WatchEntry(relative, size, modified_ns, digest))
        snapshot = WatchSnapshot(payload["root"], tuple(entries), False)
        if expected_root is not None:
            if Path(snapshot.root).resolve() != Path(expected_root).expanduser().resolve():
                raise ValidationError("Stored watch state belongs to a different folder.")
        return snapshot

    def save(self, snapshot: WatchSnapshot) -> Path:
        """Atomically replace the saved state; truncated snapshots are never persisted."""
        if (
            not isinstance(snapshot, WatchSnapshot)
            or snapshot.truncated
            or not isinstance(snapshot.root, str)
            or not snapshot.root
        ):
            raise ValidationError(
                "Only complete folder snapshots with a valid root can be persisted."
            )
        if len(snapshot.entries) > MAX_WATCH_FILES:
            raise ValidationError("Watch state exceeds the maximum file count.")
        seen_paths: set[str] = set()
        for item in snapshot.entries:
            if not isinstance(item, WatchEntry):
                raise ValidationError("Watch snapshot contains an invalid entry.")
            relative = item.relative_path
            if not isinstance(relative, str):
                raise ValidationError("Watch snapshot entry path must be text.")
            relative_path = PurePosixPath(relative)
            if (
                not relative
                or relative in {".", ".."}
                or "\\" in relative
                or "\x00" in relative
                or relative_path.is_absolute()
                or any(part in {"", ".", ".."} for part in relative_path.parts)
                or relative in seen_paths
                or type(item.size) is not int
                or not 0 <= item.size <= MAX_WATCH_BYTES
                or type(item.modified_ns) is not int
                or item.modified_ns < 0
                or not isinstance(item.sha256, str)
                or len(item.sha256) != 64
                or any(character not in "0123456789abcdef" for character in item.sha256)
            ):
                raise ValidationError("Watch snapshot entry is outside allowed bounds.")
            seen_paths.add(relative)
        payload = {
            "schema_version": 1,
            "root": snapshot.root,
            "entries": [
                {
                    "relative_path": item.relative_path,
                    "size": item.size,
                    "modified_ns": item.modified_ns,
                    "sha256": item.sha256,
                }
                for item in snapshot.entries
            ],
            "truncated": False,
        }
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if len(encoded.encode("utf-8")) > self.MAX_STATE_BYTES:
            raise ValidationError("Watch state exceeds the 2 MB persistence limit.")
        if self.path.is_symlink():
            raise ValidationError("Watch state path must not be a symbolic link.")
        temporary_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent,
                prefix=f".{self.path.name}.", suffix=".tmp", delete=False,
            ) as temporary:
                temporary.write(encoded)
                temporary.flush()
                os.fsync(temporary.fileno())
                temporary_name = temporary.name
            os.replace(temporary_name, self.path)
        except OSError as error:
            raise ValidationError(f"Unable to persist watch state: {error}") from error
        finally:
            if temporary_name and os.path.exists(temporary_name):
                os.unlink(temporary_name)
        # Read-after-write validation prevents accepting malformed persisted state.
        self.load(expected_root=snapshot.root)
        return self.path

    def update(self, snapshot: WatchSnapshot) -> tuple[WatchEvent, ...]:
        """Compare with the last saved snapshot, persist the new one, and return changes."""
        previous = self.load(expected_root=snapshot.root)
        events = compare_snapshots(previous, snapshot) if previous is not None else ()
        self.save(snapshot)
        return events
