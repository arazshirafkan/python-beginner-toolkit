"""Local-first automation helpers with bounded, preview-first operations."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import stat
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from python_toolkit.core.errors import ValidationError

MAX_CSV_BYTES = 50_000_000
MAX_CSV_ROWS = 100_000
MAX_BACKUP_FILES = 10_000
MAX_BACKUP_BYTES = 500_000_000
_MANIFEST_NAME = "python-toolkit-backup-manifest.json"


@dataclass(frozen=True, slots=True)
class NumericColumnSummary:
    name: str
    count: int
    minimum: float
    maximum: float
    mean: float


@dataclass(frozen=True, slots=True)
class CSVProfile:
    path: str
    row_count: int
    columns: tuple[str, ...]
    numeric_columns: tuple[NumericColumnSummary, ...]


@dataclass(frozen=True, slots=True)
class RenamePreview:
    source: str
    destination: str


@dataclass(frozen=True, slots=True)
class BackupPreview:
    archive: str
    file_count: int
    total_bytes: int
    paths: tuple[str, ...]


def profile_csv(path: str | Path, *, max_rows: int = MAX_CSV_ROWS) -> CSVProfile:
    """Stream a CSV file and summarize numeric columns without loading it all."""
    if type(max_rows) is not int or not 1 <= max_rows <= MAX_CSV_ROWS:
        raise ValidationError(f"max_rows must be between 1 and {MAX_CSV_ROWS}.")
    target = Path(path).expanduser()
    if target.is_symlink() or not target.is_file():
        raise ValidationError("CSV path must be an existing non-symlink file.")
    if target.stat().st_size > MAX_CSV_BYTES:
        raise ValidationError("CSV file exceeds the 50 MB profiling limit.")
    try:
        with target.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise ValidationError("CSV file must contain a header row.")
            columns = tuple(reader.fieldnames)
            if len(set(columns)) != len(columns) or any(not item for item in columns):
                raise ValidationError("CSV headers must be non-empty and unique.")
            numeric: dict[str, list[float]] = {name: [] for name in columns}
            row_count = 0
            for row in reader:
                row_count += 1
                if row_count > max_rows:
                    raise ValidationError(f"CSV exceeds the {max_rows}-row profiling limit.")
                if None in row:
                    raise ValidationError("CSV rows contain more values than the header.")
                for name in columns:
                    value = (row.get(name) or "").strip()
                    if not value:
                        continue
                    try:
                        number = float(value)
                    except ValueError:
                        numeric.pop(name, None)
                        continue
                    if not math.isfinite(number):
                        numeric.pop(name, None)
                        continue
                    if name in numeric:
                        numeric[name].append(number)
    except (OSError, UnicodeError, csv.Error) as error:
        raise ValidationError(f"Unable to profile CSV file: {error}") from error

    summaries = tuple(
        NumericColumnSummary(
            name=name,
            count=len(values),
            minimum=min(values),
            maximum=max(values),
            mean=sum(values) / len(values),
        )
        for name, values in numeric.items()
        if values
    )
    return CSVProfile(str(target), row_count, columns, summaries)


def preview_batch_rename(
    directory: str | Path,
    *,
    prefix: str = "",
    suffix: str = "",
    extension: str | None = None,
) -> tuple[RenamePreview, ...]:
    """Preview a non-recursive batch rename; never changes the filesystem."""
    root = Path(directory).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("Rename root must be an existing non-symlink directory.")
    if any(separator in prefix + suffix for separator in ("/", "\\", "\x00")):
        raise ValidationError("Prefix and suffix must not contain path separators.")
    normalized_extension = None
    if extension is not None:
        normalized_extension = extension.casefold()
        if not normalized_extension.startswith("."):
            normalized_extension = "." + normalized_extension
    previews: list[RenamePreview] = []
    destinations: set[Path] = set()
    for source in sorted(root.iterdir(), key=lambda item: item.name.casefold()):
        if source.is_symlink() or not source.is_file():
            continue
        if normalized_extension and source.suffix.casefold() != normalized_extension:
            continue
        destination = source.with_name(f"{prefix}{source.stem}{suffix}{source.suffix}")
        if destination == source:
            continue
        if destination.exists() or destination in destinations:
            raise ValidationError(f"Batch rename destination already exists: {destination.name}")
        destinations.add(destination)
        previews.append(RenamePreview(str(source), str(destination)))
    return tuple(previews)


def apply_batch_rename(
    previews: tuple[RenamePreview, ...],
    *,
    confirm: bool = False,
) -> tuple[str, ...]:
    """Apply a previously reviewed rename plan with collision checks and rollback."""
    if not confirm:
        raise ValidationError("Batch rename requires explicit confirmation.")
    if not isinstance(previews, tuple) or len(previews) > 1_000:
        raise ValidationError("Batch rename plan must be a tuple of at most 1000 items.")
    sources: set[Path] = set()
    destinations: set[Path] = set()
    normalized: list[tuple[Path, Path]] = []
    for item in previews:
        if not isinstance(item, RenamePreview):
            raise ValidationError("Batch rename plan contains an invalid item.")
        source = Path(item.source)
        destination = Path(item.destination)
        if source.parent.resolve() != destination.parent.resolve():
            raise ValidationError("Batch rename cannot move files between directories.")
        if source.is_symlink() or destination.is_symlink() or not source.is_file():
            raise ValidationError("Batch rename source must be a regular non-symlink file.")
        if source in sources or destination in destinations:
            raise ValidationError("Batch rename plan contains duplicate paths.")
        sources.add(source)
        destinations.add(destination)
        normalized.append((source, destination))
    if destinations.intersection(sources):
        raise ValidationError("Batch rename plans cannot overwrite another source path.")
    for source, destination in normalized:
        if not source.exists() or destination.exists():
            raise ValidationError("Batch rename plan is stale or a destination now exists.")

    completed: list[tuple[Path, Path]] = []
    try:
        for source, destination in normalized:
            # Hard-link creation is atomic and fails rather than overwriting a new destination.
            os.link(source, destination, follow_symlinks=False)
            try:
                source.unlink()
            except OSError:
                destination.unlink(missing_ok=True)
                raise
            completed.append((source, destination))
    except OSError as error:
        rollback_errors: list[str] = []
        for source, destination in reversed(completed):
            try:
                if not source.exists():
                    os.link(destination, source, follow_symlinks=False)
                destination.unlink()
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if rollback_errors:
            raise ValidationError(
                "Batch rename failed and rollback was incomplete: "
                + "; ".join(rollback_errors)
            ) from error
        raise ValidationError(
            f"Batch rename failed; completed changes were rolled back: {error}"
        ) from error
    return tuple(str(destination) for _, destination in completed)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def create_backup(
    source_directory: str | Path,
    destination: str | Path,
    *,
    confirm: bool = False,
) -> Path:
    """Create a checksummed ZIP backup; explicit confirmation is mandatory."""
    if not confirm:
        raise ValidationError("Backup creation requires explicit confirmation.")
    source = Path(source_directory).expanduser()
    target = Path(destination).expanduser()
    if source.is_symlink() or not source.is_dir():
        raise ValidationError("Backup source must be an existing non-symlink directory.")
    if target.exists() or target.is_symlink():
        raise ValidationError("Backup destination already exists.")
    if not target.parent.is_dir() or target.parent.is_symlink():
        raise ValidationError("Backup destination parent must be an existing directory.")

    files: list[tuple[Path, str, int, str]] = []
    total_bytes = 0
    for current, dirnames, filenames in os.walk(source, followlinks=False):
        current_path = Path(current)
        dirnames[:] = sorted(
            name for name in dirnames if not (current_path / name).is_symlink()
        )
        for name in sorted(filenames):
            path = current_path / name
            if path.is_symlink() or not path.is_file():
                continue
            relative = path.relative_to(source).as_posix()
            if relative == _MANIFEST_NAME:
                raise ValidationError(
                    f"Source contains a reserved backup manifest name: {relative}"
                )
            size = path.stat().st_size
            total_bytes += size
            if len(files) >= MAX_BACKUP_FILES or total_bytes > MAX_BACKUP_BYTES:
                raise ValidationError("Backup exceeds the file-count or 500 MB size limit.")
            files.append((path, relative, size, _sha256(path)))

    manifest: dict[str, Any] = {
        "format_version": 1,
        "files": [
            {"path": relative, "size": size, "sha256": checksum}
            for _, relative, size, checksum in files
        ],
    }
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=".python-toolkit-backup-", suffix=".zip",
            dir=target.parent, delete=False,
        ) as temporary:
            temporary_path = Path(temporary.name)
        with zipfile.ZipFile(temporary_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, relative, _, _ in files:
                archive.write(path, relative)
            archive.writestr(
                _MANIFEST_NAME,
                json.dumps(manifest, ensure_ascii=False, sort_keys=True),
            )
        # Validate the completed archive before publishing it. This catches source files
        # that changed between the initial hash pass and ZIP serialization.
        preview_backup_restore(temporary_path)
        # A same-directory hard link publishes atomically without replacing a raced-in target.
        try:
            os.link(temporary_path, target, follow_symlinks=False)
        except FileExistsError as error:
            raise ValidationError(
                "Backup destination appeared during creation."
            ) from error
        temporary_path.unlink()
        return target
    except (OSError, zipfile.BadZipFile) as error:
        raise ValidationError(f"Unable to create backup: {error}") from error
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def preview_backup_restore(archive_path: str | Path) -> BackupPreview:
    """Validate archive paths and checksums without extracting any content."""
    target = Path(archive_path).expanduser()
    if target.is_symlink() or not target.is_file():
        raise ValidationError("Backup archive must be an existing non-symlink file.")
    try:
        with zipfile.ZipFile(target, "r") as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or _MANIFEST_NAME not in names:
                raise ValidationError("Backup archive has duplicate entries or no manifest.")
            for info in archive.infolist():
                name = info.filename
                relative = PurePosixPath(name)
                mode = info.external_attr >> 16
                if (
                    relative.is_absolute()
                    or ".." in relative.parts
                    or "\\" in name
                    or (relative.parts and relative.parts[0].endswith(":"))
                    or str(relative) != name
                    or any(":" in part or part in {"", ".", ".."} for part in relative.parts)
                    or "\x00" in name
                    or info.is_dir()
                    or stat.S_ISLNK(mode)
                ):
                    raise ValidationError("Backup archive contains an unsafe path or entry type.")
            manifest_info = archive.getinfo(_MANIFEST_NAME)
            if manifest_info.file_size > 1_000_000:
                raise ValidationError("Backup manifest exceeds the 1 MB limit.")
            manifest = json.loads(archive.read(_MANIFEST_NAME))
            if not isinstance(manifest, dict) or manifest.get("format_version") != 1:
                raise ValidationError("Unsupported backup manifest version.")
            records = manifest.get("files")
            if not isinstance(records, list):
                raise ValidationError("Backup manifest file list is invalid.")
            if len(records) > MAX_BACKUP_FILES:
                raise ValidationError("Backup exceeds the supported file-count limit.")
            expected: dict[str, dict[str, Any]] = {}
            declared_total = 0
            for record in records:
                if not isinstance(record, dict):
                    raise ValidationError("Backup manifest contains an invalid file record.")
                record_path = record.get("path")
                size = record.get("size")
                checksum = record.get("sha256")
                if (
                    not isinstance(record_path, str)
                    or type(size) is not int
                    or size < 0
                    or not isinstance(checksum, str)
                    or not re.fullmatch(r"[a-f0-9]{64}", checksum)
                ):
                    raise ValidationError("Backup manifest contains invalid file metadata.")
                if record_path in expected:
                    raise ValidationError("Backup manifest contains duplicate file paths.")
                expected[record_path] = record
                declared_total += size
            if declared_total > MAX_BACKUP_BYTES:
                raise ValidationError("Backup exceeds the 500 MB restore limit.")
            actual = set(names) - {_MANIFEST_NAME}
            if actual != set(expected):
                raise ValidationError("Backup contents do not match the manifest.")
            info_by_name = {info.filename: info for info in archive.infolist()}
            if any(info_by_name[name].file_size != expected[name]["size"] for name in actual):
                raise ValidationError("Backup file sizes do not match the manifest.")
            total = 0
            for name in sorted(actual):
                record = expected[name]
                digest = hashlib.sha256()
                size = 0
                with archive.open(name, "r") as handle:
                    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                        size += len(chunk)
                        if size > record["size"] or size > MAX_BACKUP_BYTES:
                            raise ValidationError(f"Backup integrity check failed for {name}.")
                        digest.update(chunk)
                if size != record["size"] or digest.hexdigest() != record["sha256"]:
                    raise ValidationError(f"Backup integrity check failed for {name}.")
                total += size
            if total > MAX_BACKUP_BYTES:
                raise ValidationError("Backup exceeds supported restore limits.")
            return BackupPreview(str(target), len(actual), total, tuple(sorted(actual)))
    except (OSError, zipfile.BadZipFile, json.JSONDecodeError, KeyError, TypeError) as error:
        if isinstance(error, ValidationError):
            raise
        raise ValidationError(f"Unable to validate backup archive: {error}") from error



def restore_backup(
    archive_path: str | Path,
    destination_directory: str | Path,
    *,
    confirm: bool = False,
) -> tuple[str, ...]:
    """Restore a verified archive without overwriting existing files.

    Files are streamed to same-directory temporary files, verified against the
    manifest, and published with no-overwrite hard links. Newly created files
    and directories are rolled back if any operation fails.
    """
    if not confirm:
        raise ValidationError("Backup restore requires explicit confirmation.")
    preview = preview_backup_restore(archive_path)
    root = Path(destination_directory).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("Restore destination must be an existing non-symlink directory.")
    root = root.resolve()

    destinations: list[tuple[str, Path]] = []
    directories_to_create: set[Path] = set()
    for relative_name in preview.paths:
        relative = PurePosixPath(relative_name)
        if (
            relative.is_absolute()
            or str(relative) != relative_name
            or not relative.parts
            or any(":" in part or part in {"", ".", ".."} for part in relative.parts)
        ):
            raise ValidationError("Backup contains an unsafe restore path.")
        current = root
        for part in relative.parts[:-1]:
            current = current / part
            if current.exists() or current.is_symlink():
                if current.is_symlink() or not current.is_dir():
                    raise ValidationError("Restore path contains a symlink or non-directory.")
            else:
                directories_to_create.add(current)
        destination = root.joinpath(*relative.parts)
        if destination.exists() or destination.is_symlink():
            raise ValidationError(f"Restore would overwrite an existing path: {relative_name}")
        destinations.append((relative_name, destination))

    created_directories: list[Path] = []
    created_files: list[Path] = []
    temporary_files: list[Path] = []
    try:
        for directory in sorted(directories_to_create, key=lambda item: len(item.parts)):
            if directory.exists() or directory.is_symlink():
                if directory.is_symlink() or not directory.is_dir():
                    raise ValidationError("Restore directory changed during preflight.")
                continue
            directory.mkdir()
            created_directories.append(directory)

        target_archive = Path(archive_path).expanduser()
        with zipfile.ZipFile(target_archive, "r") as archive:
            manifest = json.loads(archive.read(_MANIFEST_NAME))
            records = {
                record["path"]: record for record in manifest["files"]
            }
            for relative_name, destination in destinations:
                if destination.exists() or destination.is_symlink():
                    raise ValidationError(
                        f"Restore destination appeared during extraction: {relative_name}"
                    )
                parent = destination.parent
                if parent.is_symlink() or not parent.is_dir():
                    raise ValidationError("Restore parent changed during extraction.")
                record = records[relative_name]
                digest = hashlib.sha256()
                written = 0
                temporary_path: Path | None = None
                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    prefix=".python-toolkit-restore-",
                    suffix=".tmp",
                    dir=parent,
                    delete=False,
                ) as temporary:
                    temporary_path = Path(temporary.name)
                    temporary_files.append(temporary_path)
                    with archive.open(relative_name, "r") as source:
                        for chunk in iter(lambda: source.read(1024 * 1024), b""):
                            written += len(chunk)
                            if written > record["size"] or written > MAX_BACKUP_BYTES:
                                raise ValidationError(
                                    f"Backup integrity check failed for {relative_name}."
                                )
                            digest.update(chunk)
                            temporary.write(chunk)
                    temporary.flush()
                    os.fsync(temporary.fileno())
                if (
                    written != record["size"]
                    or digest.hexdigest() != record["sha256"]
                ):
                    raise ValidationError(
                        f"Backup integrity check failed for {relative_name}."
                    )
                os.link(temporary_path, destination, follow_symlinks=False)
                created_files.append(destination)
                temporary_path.unlink()
                temporary_files.remove(temporary_path)
        return tuple(str(destination) for _, destination in destinations)
    except (OSError, zipfile.BadZipFile, json.JSONDecodeError, KeyError, TypeError) as error:
        rollback_errors: list[str] = []
        for path in reversed(created_files):
            try:
                path.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        for path in reversed(temporary_files):
            try:
                path.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        for path in sorted(created_directories, key=lambda item: len(item.parts), reverse=True):
            try:
                path.rmdir()
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if rollback_errors:
            raise ValidationError(
                "Restore failed and rollback was incomplete: " + "; ".join(rollback_errors)
            ) from error
        raise ValidationError(
            f"Unable to restore backup; changes were rolled back: {error}"
        ) from error
    except ValidationError as error:
        rollback_errors = []
        for path in reversed(created_files):
            try:
                path.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        for path in reversed(temporary_files):
            try:
                path.unlink(missing_ok=True)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        for path in sorted(created_directories, key=lambda item: len(item.parts), reverse=True):
            try:
                path.rmdir()
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if rollback_errors:
            raise ValidationError(
                "Restore failed and rollback was incomplete: " + "; ".join(rollback_errors)
            ) from error
        raise
