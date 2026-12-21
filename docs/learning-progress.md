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
lesson stays completed if a later attempt scores lower. The database also retains individual
attempt score records for future reporting.

## Preferences

Preferences are JSON values stored by key. Defaults are `language=en` and
`show_hints=true`; stored values override those defaults:

```bash
python -m python_toolkit learn settings set language '"fa"'
python -m python_toolkit learn settings set show_hints true
python -m python_toolkit learn settings list
```

Keys are limited to 80 characters and each encoded value to 16 KiB.

## Backup and restore

Export creates a versioned UTF-8 JSON backup using a temporary file and atomic replacement.
Existing destinations are protected unless `--overwrite` is supplied.

```bash
python -m python_toolkit learn export ./learning-backup.json
python -m python_toolkit learn export ./learning-backup.json --overwrite
python -m python_toolkit learn import ./learning-backup.json
python -m python_toolkit learn import ./learning-backup.json --replace
```

Import validates the complete document before opening a write transaction. The default mode
merges records without lowering attempt counts, best scores, or completion state. Settings
from the backup update matching keys. `--replace` explicitly clears existing aggregate
progress and preferences before importing. Import files must be regular non-symlink files
and no larger than 1 MiB. Unknown schema versions, lessons, duplicate lesson entries,
invalid ranges, non-finite JSON numbers, and oversized settings are rejected.

## Schema and migrations

SQLite's `PRAGMA user_version` tracks the schema version. Version 1 creates:

- `learning_progress`: one aggregate row per lesson.
- `learning_attempts`: append-only quiz attempt records.
- `settings`: JSON-encoded local preferences.

Future schema changes must add a sequential migration and tests for both a fresh database and
an existing prior-version database. Databases with a newer unsupported schema are rejected
rather than silently modified.

All database and export tests use temporary directories. Other toolkit commands remain
independent of persistence and continue to work without opening a database.
