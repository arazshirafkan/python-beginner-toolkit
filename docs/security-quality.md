# Security, quality, and compatibility

Phase 9 is the release-hardening pass before the 1.0 packaging phase.

## Automated checks

The GitHub Actions workflow runs the complete test suite, Ruff, and strict mypy on:

| Operating system | Python versions |
|---|---|
| Ubuntu | 3.11, 3.12, 3.13, 3.14 |
| Windows | 3.11, 3.12, 3.13, 3.14 |
| macOS 15 Intel | 3.11 |

A separate Ubuntu/Python 3.13 job performs:

- Bandit static security analysis against application source.
- `pip-audit` against the installed project and development environment.
- Source and wheel builds using the standard Python build frontend.
- Distribution metadata validation with Twine.
- Representative text and filesystem performance smoke checks.

Dependabot checks Python and GitHub Actions dependencies weekly. Runtime dependencies remain empty; audit and build tools are CI/development-only.

## Manual checks before a release

From a clean environment:

~~~bash
python -m pip install -e ".[dev]"
ruff check src tests scripts
mypy
pytest
python -m pip install bandit pip-audit build twine
bandit -q -r src -ll
pip-audit
python -m build
python -m twine check dist/*
python scripts/performance_smoke.py
~~~

## Security review

- No application code uses `eval`, `exec`, shell execution, subprocesses, or dynamic code loading.
- Learning answers are compared as bounded values; submitted code is not executed.
- JSON parsers reject duplicate object keys and non-standard numeric constants.
- Text/CSV inputs, learning exports, settings, and attempt history have explicit resource bounds.
- Learning imports validate the complete payload before making transactional changes.
- File scans do not follow symbolic links; mutation is preview-first, requires confirmation, and refuses existing destinations.
- SQLite uses parameterized SQL, foreign-key enforcement, a busy timeout, and versioned schema migrations.
- The package does not open network listeners or transmit learning data.

See [SECURITY.md](../SECURITY.md) for private vulnerability reporting and limitations.

## Performance smoke methodology

The CI smoke script measures text statistics and Unicode normalization over a repeatable text input, then scans a temporary directory containing 16 files with approximately 4 MiB of data. Each operation has a generous 30-second ceiling. Timings are printed for trend visibility; this is a regression smoke check, not a statistically rigorous benchmark.

All generated files live in a temporary directory and are removed automatically. No user files or persistent learning databases are read or modified.

## Compatibility and known limitations

- Python 3.11+ is the declared baseline; the CI matrix verifies 3.11 through 3.14 on Ubuntu and Windows, with an additional macOS Intel smoke job on 3.11.
- File rename/move uses exclusive hard-link creation and therefore requires hard-link support and a same-filesystem destination. Cross-filesystem moves are rejected.
- Filesystem checks reduce common accidental hazards but are not a security boundary against a hostile process that can concurrently replace paths. Use mutation commands only in directories controlled by the current user.
- Learning progress and preferences are stored locally without encryption. OS account permissions protect the database; exported backups should be treated as personal data.
- The application does not promise secure deletion of database pages, backups, or filesystem snapshots.
- Performance timings vary by runner and are intended to catch severe regressions, not to compare hardware.
