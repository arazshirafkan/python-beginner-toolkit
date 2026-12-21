# Learning Progress and Local Preferences

The Learning Lab stores progress locally in SQLite. No account, network connection,
or third-party runtime package is required.

## Database location

By default, the CLI uses:

- Windows: `%USERPROFILE%\\.python-beginner-toolkit\\progress.sqlite3`
- macOS/Linux: `~/.python-beginner-toolkit/progress.sqlite3`

Override the location for any learning command with `--database`:

```bash
python -m python_toolkit learn --database ./data/progress.sqlite3 progress
```

The parent directory is created when storage is first used. Listing lessons and reading
lesson content do not create a database. Quiz attempts are saved automatically.

## Progress commands

```bash
python -m python_toolkit learn progress
python -m python_toolkit learn next
python -m python_toolkit learn quiz basics --answers '{"basics-1":"b","basics-2":"#"}'
python -m python_toolkit learn --database ./data/progress.sqlite3 progress
```

Each quiz attempt updates the attempt count, best score, and completion state. A completed
lesson stays completed if a later attempt scores lower. The database retains individual
attempt records, including a stable identifier, score, answer counts, result, and timestamp.

## Preferences

Preferences are JSON values stored by key. Defaults are `language=en` and
`show_hints=true`; stored values override those defaults:

```bash
python -m python_toolkit learn settings set language '"fa"'
python -m python_toolkit learn settings set show_hints true
python -m python_toolkit learn settings list
```

At most 100 custom settings can be stored. Keys are limited to 80 characters and each
encoded value to 16 KiB.

## Backup and restore

Export creates a versioned UTF-8 JSON backup (format version 2) containing aggregate progress,
individual quiz attempts, and preferences. It writes through a same-directory temporary file
and an atomic filesystem operation. Existing destinations are protected even if another
process creates the destination during export, unless `--overwrite` is supplied. Backups are
limited to 1 MiB and 10,000 attempts so every generated backup can be imported.

```bash
python -m python_toolkit learn export ./learning-backup.json
python -m python_toolkit learn export ./learning-backup.json --overwrite
python -m python_toolkit learn import ./learning-backup.json
python -m python_toolkit learn import ./learning-backup.json --replace
```

Import validates the complete document before opening a write transaction. The default mode
merges unique attempt records and recalculates aggregate attempt counts from the deduplicated
history. Best scores and completion state cannot regress. Attempt records use stable IDs, so
importing the same backup repeatedly does not duplicate history.
Settings from the backup update matching keys. `--replace` explicitly clears existing
aggregate progress, attempt history, and preferences before importing. Import files must be
regular non-symlink files
and no larger than 1 MiB. Unknown schema versions, lessons, duplicate lesson entries,
invalid ranges, inconsistent attempt history, duplicate JSON keys, non-standard JSON
constants, non-finite numbers, and oversized settings are rejected.

## Schema and migrations

SQLite's `PRAGMA user_version` tracks the schema version. Version 1 creates:

- `learning_progress`: one aggregate row per lesson.
- `learning_attempts`: append-only quiz attempt records with stable unique IDs.
- `settings`: JSON-encoded local preferences.

The portable JSON backup has its own version number, independent of the SQLite schema version.
Version 2 includes all attempt records; older or unknown backup versions are rejected.

Future schema changes must add a sequential migration and tests for both a fresh database and
an existing prior-version database. Databases with a newer unsupported schema are rejected
rather than silently modified.

All database and export tests use temporary directories. Other toolkit commands remain
independent of persistence and continue to work without opening a database.
