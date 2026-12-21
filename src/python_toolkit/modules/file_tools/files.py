"""Safe, local filesystem inspection and explicitly confirmed file operations."""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from python_toolkit.core.errors import ValidationError

_HASH_CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True, slots=True)
class FileInfo:
    """Metadata for one filesystem entry."""

    path: str
    name: str
    size_bytes: int
    is_file: bool
    is_directory: bool
    is_symlink: bool
    suffix: str


@dataclass(frozen=True, slots=True)
class DirectoryReport:
    """Aggregate size and entry counts for a directory."""

    path: str
    file_count: int
    directory_count: int
    total_size_bytes: int


@dataclass(frozen=True, slots=True)
class DuplicateGroup:
    """Files with identical SHA-256 content."""

    sha256: str
    size_bytes: int
    paths: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class FileOperationPreview:
    """A non-mutating description of a proposed file operation."""

    operation: str
    source: str
    destination: str


def _raise_walk_error(error: OSError) -> None:
    """Make os.walk permission and traversal failures visible to callers."""
    raise error


def _path(value: str | os.PathLike[str]) -> Path:
    try:
        return Path(value).expanduser()
    except (TypeError, ValueError, OSError) as error:
        raise ValidationError("Invalid filesystem path.") from error


def _existing(value: str | os.PathLike[str]) -> Path:
    path = _path(value)
    try:
        if not path.exists() and not path.is_symlink():
            raise ValidationError(f"Path does not exist: {path}")
    except OSError as error:
        raise ValidationError(f"Cannot access path: {path}") from error
    return path


def _file_info(path: Path) -> FileInfo:
    try:
        symlink = path.is_symlink()
        is_file = path.is_file() and not symlink
        is_directory = path.is_dir() and not symlink
        size = path.stat(follow_symlinks=False).st_size if is_file else 0
        return FileInfo(
            path=str(path),
            name=path.name or str(path),
            size_bytes=size,
            is_file=is_file,
            is_directory=is_directory,
            is_symlink=symlink,
            suffix=path.suffix.lower() if is_file else "",
        )
    except OSError as error:
        raise ValidationError(f"Cannot inspect path: {path}") from error


def inspect_path(value: str | os.PathLike[str]) -> FileInfo:
    """Return metadata without following a symbolic link."""
    return _file_info(_existing(value))


def inspect_directory(
    value: str | os.PathLike[str], *, recursive: bool = True
) -> DirectoryReport:
    """Summarize regular files and real directories; never follow symlinks."""
    root = _existing(value)
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("A real directory path is required.")
    files = 0
    directories = 0
    total = 0
    try:
        if recursive:
            for current, dirnames, filenames in os.walk(
                root, followlinks=False, onerror=_raise_walk_error
            ):
                current_path = Path(current)
                real_dirs = [
                    name for name in dirnames
                    if not (current_path / name).is_symlink()
                ]
                dirnames[:] = real_dirs
                directories += len(real_dirs)
                for name in filenames:
                    item = current_path / name
                    if item.is_symlink() or not item.is_file():
                        continue
                    files += 1
                    total += item.stat().st_size
        else:
            with os.scandir(root) as entries:
                for entry in entries:
                    if entry.is_symlink():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        directories += 1
                    elif entry.is_file(follow_symlinks=False):
                        files += 1
                        total += entry.stat(follow_symlinks=False).st_size
    except OSError as error:
        raise ValidationError(f"Cannot scan directory: {root}") from error
    return DirectoryReport(str(root), files, directories, total)


def find_files(
    value: str | os.PathLike[str],
    *,
    pattern: str = "*",
    extensions: tuple[str, ...] = (),
    min_size: int | None = None,
    max_size: int | None = None,
    recursive: bool = True,
) -> tuple[FileInfo, ...]:
    """Find regular files by glob pattern, extension, and inclusive size bounds."""
    root = _existing(value)
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("A real directory path is required.")
    if not pattern or "/" in pattern or "\\\\" in pattern or Path(pattern).name != pattern:
        raise ValidationError("Pattern must be a non-empty filename pattern.")
    if min_size is not None and min_size < 0:
        raise ValidationError("Minimum size cannot be negative.")
    if max_size is not None and max_size < 0:
        raise ValidationError("Maximum size cannot be negative.")
    if min_size is not None and max_size is not None and min_size > max_size:
        raise ValidationError("Minimum size cannot exceed maximum size.")
    normalized = tuple(
        extension.lower() if extension.startswith(".") else f".{extension.lower()}"
        for extension in extensions
    )
    found: list[FileInfo] = []
    try:
        walker = os.walk(root, followlinks=False, onerror=_raise_walk_error)
        for current, dirnames, filenames in walker:
            current_path = Path(current)
            dirnames[:] = sorted(
                name for name in dirnames if not (current_path / name).is_symlink()
            ) if recursive else []
            for name in sorted(filenames):
                item = current_path / name
                if item.is_symlink() or not item.is_file() or not item.match(pattern):
                    continue
                info = _file_info(item)
                if normalized and info.suffix not in normalized:
                    continue
                if min_size is not None and info.size_bytes < min_size:
                    continue
                if max_size is not None and info.size_bytes > max_size:
                    continue
                found.append(info)
            if not recursive:
                break
    except OSError as error:
        raise ValidationError(f"Cannot search directory: {root}") from error
    return tuple(found)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(_HASH_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(value: str | os.PathLike[str]) -> tuple[DuplicateGroup, ...]:
    """Find duplicate regular files using size pre-filtering and streaming SHA-256."""
    root = _existing(value)
    if root.is_symlink() or not root.is_dir():
        raise ValidationError("A real directory path is required.")
    by_size: dict[int, list[Path]] = {}
    try:
        for current, dirnames, filenames in os.walk(
            root, followlinks=False, onerror=_raise_walk_error
        ):
            current_path = Path(current)
            dirnames[:] = [
                name for name in dirnames if not (current_path / name).is_symlink()
            ]
            for name in filenames:
                item = current_path / name
                if item.is_symlink() or not item.is_file():
                    continue
                by_size.setdefault(item.stat().st_size, []).append(item)
        groups: list[DuplicateGroup] = []
        for size, candidates in by_size.items():
            if len(candidates) < 2:
                continue
            by_hash: dict[str, list[str]] = {}
            for candidate in candidates:
                by_hash.setdefault(_sha256(candidate), []).append(str(candidate))
            for digest, paths in by_hash.items():
                if len(paths) > 1:
                    groups.append(DuplicateGroup(digest, size, tuple(sorted(paths))))
    except OSError as error:
        raise ValidationError(f"Cannot hash files under: {root}") from error
    return tuple(sorted(groups, key=lambda group: (group.size_bytes, group.sha256)))


def preview_rename(
    source: str | os.PathLike[str], new_name: str
) -> FileOperationPreview:
    """Preview a same-directory rename without changing the filesystem."""
    original = _existing(source)
    if original.is_symlink() or not original.is_file():
        raise ValidationError("Rename supports regular files only.")
    if not new_name or Path(new_name).name != new_name or new_name in {".", ".."}:
        raise ValidationError("New name must be a plain filename, not a path.")
    destination = original.with_name(new_name)
    if destination == original:
        raise ValidationError("Source and destination are identical.")
    if destination.exists() or destination.is_symlink():
        raise ValidationError(f"Destination already exists: {destination}")
    return FileOperationPreview("rename", str(original), str(destination))


def preview_move(
    source: str | os.PathLike[str], destination_directory: str | os.PathLike[str]
) -> FileOperationPreview:
    """Preview moving a regular file into an existing directory."""
    original = _existing(source)
    directory = _existing(destination_directory)
    if original.is_symlink() or not original.is_file():
        raise ValidationError("Move supports regular files only.")
    if directory.is_symlink() or not directory.is_dir():
        raise ValidationError("Destination must be a real directory.")
    destination = directory / original.name
    if destination == original:
        raise ValidationError("Source is already in the destination directory.")
    if destination.exists() or destination.is_symlink():
        raise ValidationError(f"Destination already exists: {destination}")
    return FileOperationPreview("move", str(original), str(destination))


def execute_file_operation(
    preview: FileOperationPreview, *, confirm: bool = False
) -> str:
    """Execute a preview only after explicit confirmation; never overwrite a target.

    The operation uses an exclusive hard-link creation before unlinking the source.
    This makes destination creation atomic and intentionally rejects cross-filesystem
    moves rather than silently falling back to an overwrite-prone copy.
    """
    if not confirm:
        raise ValidationError("Explicit confirmation is required to modify files.")
    if preview.operation not in {"rename", "move"}:
        raise ValidationError("Unsupported file operation preview.")
    source = _existing(preview.source)
    destination = _path(preview.destination)
    if source.is_symlink() or not source.is_file():
        raise ValidationError("The source is no longer a regular file.")
    if preview.operation == "rename" and destination.parent != source.parent:
        raise ValidationError("A rename destination must remain in the source directory.")
    if destination.exists() or destination.is_symlink():
        raise ValidationError("The destination now exists; create a new preview.")
    if not destination.parent.is_dir():
        raise ValidationError("The destination directory no longer exists.")
    try:
        os.link(source, destination)
        try:
            source.unlink()
        except OSError:
            destination.unlink(missing_ok=True)
            raise
    except OSError as error:
        raise ValidationError(
            "File operation failed safely. The destination may be on another filesystem."
        ) from error
    return str(destination)
