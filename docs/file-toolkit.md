# File Toolkit

The File Toolkit provides local, offline filesystem inspection and cautious file organization. It uses only the Python standard library.

## Inspect files and directories

```bash
python -m python_toolkit file inspect ./path/to/file
python -m python_toolkit file inspect ./path/to/folder --shallow
```

Directory reports include regular-file count, real-directory count, and total regular-file size in bytes. Symbolic links are reported as links when inspecting one directly, but are never followed during recursive scans.

## Search and filter

```bash
python -m python_toolkit file search ./downloads --pattern "*.pdf" --extension pdf --min-size 1024
```

Search supports filename glob patterns, one or more extensions, inclusive minimum/maximum byte sizes, and recursive or shallow scanning. Results are deterministic and sorted by path traversal and filename.

## Duplicate detection

```bash
python -m python_toolkit file duplicates ./downloads
```

Files are grouped by size first, then SHA-256 is calculated in bounded 1 MiB chunks. Names and timestamps do not affect duplicate identity. The tool reports duplicates only; it never removes them.

## Preview and confirm organization

```bash
python -m python_toolkit file rename-preview ./draft.txt final.txt
python -m python_toolkit file rename ./draft.txt final.txt --confirm
python -m python_toolkit file move-preview ./draft.txt ./archive
python -m python_toolkit file move ./draft.txt ./archive --confirm
```

Preview commands never mutate the filesystem. Execution commands refuse to run without the explicit `--confirm` flag, re-check the source and destination, and never overwrite an existing destination. The implementation uses exclusive hard-link creation followed by source removal; cross-filesystem moves are rejected safely rather than copied implicitly. Operations support regular files only, not directories or symbolic links.

## Safety and limitations

- No delete command is provided.
- Scans do not follow symbolic links.
- File hashes are streamed to keep memory usage bounded.
- Execution revalidates the source type and destination immediately before mutation; if the destination appears or the source is no longer a regular file, the operation is rejected.
- Rename/move execution requires a filesystem that supports hard links and a source/destination on the same filesystem.
- Permission errors are surfaced as validation errors.
- All automated filesystem tests use pytest temporary directories.
