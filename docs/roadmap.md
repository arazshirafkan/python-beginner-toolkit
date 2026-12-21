# Project Roadmap

This roadmap is the delivery baseline after the Phase 0 repository assessment. Work should proceed in order, with each phase closed only after its acceptance criteria are met.

## Phase 0 — Repository assessment and architecture

**Status: Complete (documentation baseline)**

- [x] Inspect repository metadata, tracked files, source, README, license, and ignore rules.
- [x] Inspect commit history, branches, open issues, pull requests, releases, and main branch protection.
- [x] Record implementation gaps and risks.
- [x] Define target architecture and technology choices.
- [x] Define staged delivery and quality gates.

## Phase 1 — Foundation and modular core

**Status: Complete.** Implemented and merged through PR #2, PR #3, PR #4, and PR #5.

- [x] Establish the src/python_toolkit package.
- [x] Separate the existing features into domain functions and CLI adapters while preserving the interactive menu and legacy launcher.
- [x] Add the package entry point, console script, and pyproject.toml.
- [x] Add application configuration and an explicit built-in tool registry.
- [x] Add direct CLI commands, tool discovery, and version output.
- [x] Add pytest, Ruff, and strict mypy configuration.
- [x] Add unit tests and CLI integration tests (48 test cases).
- [x] Add GitHub Actions CI for Python 3.11–3.14 on Ubuntu and Windows, plus a macOS 15 Intel smoke job on Python 3.11.
- [x] Add contributor and development setup instructions.
- [x] Verify editable installation, direct CLI commands, lint, type checking, and tests on Ubuntu and Windows across Python 3.11–3.14.
- [ ] macOS 15 Intel smoke job: configured, but the hosted runner was still queued at Phase 1 closeout; verify when GitHub assigns the runner.

The implementation acceptance criteria are met on Ubuntu and Windows. macOS execution remains an external runner-availability verification, not a known application failure.

## Phase 2 — Math Toolkit

**Status: Complete and merged.** PR #6 was squash-merged into `main`.

- [x] Preserve the four-operation calculator as pure operations.
- [x] Add powers and real nth roots, including odd roots of negative values.
- [x] Add percentage-of, percentage change, and percentage increase/decrease.
- [x] Add integer ratio simplification and proportional total splitting.
- [x] Add mean, median, multimode, population/sample variance, and standard deviation.
- [x] Add 2D area/perimeter and 3D surface-area/volume functions for common shapes.
- [x] Add finite-number, domain, and boundary validation.
- [x] Document formulas, domain rules, floating-point precision policy, and CLI usage.
- [x] Add unit and CLI integration coverage for new capabilities.
- [x] CI passed on Ubuntu and Windows for Python 3.11, 3.12, 3.13, and 3.14.
- [ ] macOS Intel Python 3.11 verification remains queued on GitHub-hosted runner capacity.

**Test result:** 86 tests passed on Python 3.13 Ubuntu. Ruff and mypy passed.

## Phase 3 — Conversion Toolkit

**Status: Complete and merged.** PR #7 was squash-merged into `main`.

- [x] Temperature, length, mass, volume, area, speed, time, pressure, energy, and digital storage units (65 units across 10 categories).
- [x] Central unit definitions, aliases, category validation, and numeric-domain validation.
- [x] Deterministic offline conversion engine with explicit SI/IEC and US customary conventions.
- [x] Direct CLI conversion and unit-catalogue commands.
- [x] Preserve the existing Celsius-to-Fahrenheit API and exact legacy CLI output.
- [x] Document formulas, supported units, precision, and currency scope.
- [x] Add unit and CLI integration coverage for conversions and invalid inputs.
- [x] CI passed on Ubuntu and Windows for Python 3.11, 3.12, 3.13, and 3.14.
- [ ] macOS Intel Python 3.11 verification remains queued on GitHub-hosted runner capacity.

**Test result:** 117 tests passed on all 8 Ubuntu/Windows matrix jobs. Ruff and mypy passed.

Currency conversion remains an optional future online adapter; it is not required for deterministic offline conversions and has no mandatory API dependency.

## Phase 4 — Text Toolkit

**Status: Complete and merged.** PR #9 was squash-merged into `main`.

- [x] Unicode-aware text statistics, normalization, literal search, replacement, and unified diff comparison.
- [x] Correct original-string offsets for case-fold expansions such as German sharp s.
- [x] Strict JSON parsing, validation, and deterministic formatting; reject duplicate keys and non-standard constants.
- [x] CSV inspection and safe column selection/reordering with correct quoting.
- [x] Explicit input and row limits for bounded processing; malformed data maps to ValidationError.
- [x] CLI commands for text, JSON, and CSV operations.
- [x] Unit and CLI integration tests, including Persian text and Unicode edge cases.
- [x] Documentation and examples.
- [x] CI passed on Ubuntu and Windows for Python 3.11, 3.12, 3.13, and 3.14.
- [ ] macOS Intel Python 3.11 verification remains queued on GitHub-hosted runner capacity.

**Test result:** 160 tests passed on all 8 Ubuntu/Windows matrix jobs. Ruff and mypy passed.

## Phase 5 — File Toolkit

**Status: Complete and merged.** PR #10 was squash-merged into `main`.

- [x] File and directory inspection with shallow/recursive size reports.
- [x] SHA-256 duplicate detection with streaming reads and size pre-filtering.
- [x] Search and filtering by filename pattern, extension, and inclusive size bounds.
- [x] Preview-first rename and move commands for regular files.
- [x] Require explicit `--confirm` before mutation; reject existing destinations and never expose a delete command.
- [x] Do not follow symbolic links during scans; reject symlink mutation targets.
- [x] Unit and CLI integration tests use temporary directories.
- [x] User documentation and README examples.
- [x] Ruff, strict mypy, and the complete test suite passed on Ubuntu and Windows for Python 3.11–3.14 (all 8 required matrix jobs).
- [x] PR #10 squash-merged into `main`.
- [ ] macOS Intel Python 3.11 smoke job remains queued on GitHub-hosted runner capacity; verify when a runner is assigned.

**Test result:** 178 tests passed on every Ubuntu/Windows matrix job. Ruff and strict mypy passed.

Implementation note: confirmed moves use exclusive hard-link creation followed by source removal. Cross-filesystem moves are rejected safely; no implicit copy fallback is attempted.

## Phase 6 — System Toolkit

**Status: Complete. PR #11 was squash-merged after all 9 CI jobs passed.**

- [x] Read-only operating-system and Python runtime information.
- [x] CPU architecture, processor label, and logical-core count.
- [x] RAM and swap totals/availability using platform-appropriate standard-library interfaces; unavailable metrics are reported as null.
- [x] Disk usage for discovered mounted volumes, with inaccessible mounts skipped safely.
- [x] Hostname and network interface names without probing, scanning, or changing the network.
- [x] JSON and human-readable CLI output with section filtering.
- [x] Graceful handling of unsupported or unavailable platform metrics.
- [x] Unit and CLI integration tests; no third-party runtime dependencies.
- [x] Cross-platform CI acceptance and PR merge (Ubuntu and Windows, Python 3.11–3.14; macOS Intel, Python 3.11).


## Phase 7 — Python Learning Lab

**Status: Complete and merged.** PR #12 was squash-merged into `main` after all 9 CI jobs passed.

- [x] Structured beginner-to-intermediate curriculum with prerequisite-aware learning paths.
- [x] Exercises, multiple-choice and exact/numeric answer validation, and quiz feedback.
- [x] Immutable in-memory progress model with attempts, best scores, and completion state; persistence deferred to Phase 8.
- [x] No execution of arbitrary submitted code; assessment uses bounded answer comparators only.
- [x] CLI lesson catalogue, lesson reader, and quiz commands.
- [x] Unit and CLI integration tests plus user documentation.
- [x] Ruff, strict mypy, and 216 tests passed on Ubuntu and Windows for Python 3.11–3.14, plus macOS Intel Python 3.11.
- [x] PR #12 squash-merged into `main`.

Assessment scope: this phase checks submitted answers, not arbitrary Python programs. A secure code-execution sandbox is explicitly out of scope.

## Phase 8 — Persistence and user experience

**Status: Complete. PR #13 squash-merged to `main`.**

- [x] Add versioned SQLite schema using `PRAGMA user_version` and reject unsupported future schemas.
- [x] Persist learning attempts, best scores, completion state, and JSON-compatible local preferences.
- [x] Keep lesson listing and reading independent of database creation.
- [x] Add progress summary, next-lesson guidance, preference management with safe defaults, backup export, and validated import CLI commands.
- [x] Add case-insensitive keyword search across tool keys, names, and descriptions.
- [x] Write exports through a same-directory temporary file with atomic no-overwrite creation by default.
- [x] Validate import schema, lesson IDs, duplicate entries, value types, numeric bounds, setting limits, attempt-history consistency, and file size before transactional writes.
- [x] Preserve quiz attempt history in versioned JSON backups with stable IDs and idempotent imports.
- [x] Add unit and CLI integration tests using temporary directories.
- [x] Document database location, schema, migrations, preferences, and backup/restore.
- [x] Verify Ruff, strict mypy, the complete test suite, and all 9 CI matrix jobs before merge.

**Acceptance:** progress survives process restarts; import/export are validated and safe by default; local data remains local; no new runtime dependencies; unrelated toolkit commands do not require persistence.

## Phase 9 — Quality, security, and compatibility

**Status: Complete and merged.** PR #14 was squash-merged into `main`.

- [x] Review filesystem, text/CSV/JSON, SQLite, learning-import, and CLI boundaries for unsafe behavior.
- [x] Document the local threat model, vulnerability reporting process, and known limitations in `SECURITY.md`.
- [x] Add static security analysis with Bandit; the CI scan passed without actionable findings at the configured severity.
- [x] Add installed dependency vulnerability auditing with `pip-audit`; no known dependency vulnerabilities were reported. The local project itself is not published on PyPI and is therefore not independently resolved by the PyPI advisory audit.
- [x] Configure weekly Dependabot checks for Python and GitHub Actions dependencies.
- [x] Verify the compatibility matrix: Ubuntu and Windows on Python 3.11–3.14, plus macOS Intel Python 3.11.
- [x] Build source and wheel distributions and validate metadata with Twine.
- [x] Run bounded performance smoke checks for text operations and streaming duplicate-file scans; generated files use temporary directories.
- [x] Document manual release-hardening commands, performance methodology, compatibility constraints, and security limitations.
- [x] Verify Ruff, strict mypy, and the complete 244-test suite on all 9 platform/Python jobs.
- [x] Verify all 10 CI jobs on PR #14 and again on the merged `main` commit.
- [x] Squash-merge PR #14; merge commit: `879aee7e6293608285a9cc2b3fab3979d24e655a`.

**CI evidence:** PR run `50909036320` and post-merge `main` run `50909258215` both completed successfully (9 compatibility jobs + 1 security/build/performance job). The performance smoke completed successfully on Ubuntu/Python 3.13: text statistics 0.031s, Unicode normalization 0.006s, and streaming duplicate scan 0.004s on the hosted runner.

**Acceptance:** met. The package still has no mandatory third-party runtime dependencies. The dependency audit covers installed dependencies; because this project is not yet published on PyPI, it cannot produce an advisory result for the project distribution itself.

## Phase 10 — Version 1.0 release

**Status: Release preparation and automated publishing workflow merged to `main`; the manual `v1.0.0` publication trigger remains pending.**

- [x] Complete installation, quick-start, and documentation index.
- [x] Confirm MIT license and repository license metadata.
- [x] Set stable package metadata to 1.0.0 and derive distribution metadata from the package version constant.
- [x] Keep CLI `--version` tied to the same version source and update its integration test.
- [x] Add a user-facing changelog for the stable release.
- [x] Configure CI to build, validate, install, and smoke-test wheel and source distributions.
- [x] Verify all 10 CI jobs on PR #17, including Ubuntu/Windows Python 3.11–3.14, macOS Intel Python 3.11, and the security/build/artifact job.
- [x] Verify successful wheel and source distribution installation in separate clean virtual environments; both CLI version and calculation smoke tests passed.
- [x] Upload validated wheel and source archives as GitHub Actions artifact `17485227958`.
- [x] Squash-merge PR #17 into `main`; merge commit: `69643f51c954257dc51d0ce3a83b49afcce23b7e`.
- [x] Add a manually triggered GitHub Actions release workflow that builds distributions, creates the `v1.0.0` tag, and attaches wheel/source archives.
- [ ] Trigger the release workflow and verify the `v1.0.0` Git tag and GitHub Release.
- [ ] Publish to PyPI only after package identity, ownership, and release credentials are safely configured.

**CI evidence:** PR workflow run `50910543342` completed successfully with 10/10 jobs. The uploaded distribution artifact is retained until 2027-01-20.

**Additional merge evidence:** PR #18 was squash-merged into `main`; merge commit: `2fe44cb362acac477d9b8d29aba022356d97c777`. Its CI run `50911242855` completed successfully with 10/10 jobs.

**Acceptance:** package preparation, clean-artifact installation, and the repeatable release workflow are verified. Public release acceptance remains open until the manual workflow run creates and verifies the `v1.0.0` tag and GitHub Release. PyPI publication is a separate optional distribution step and is not attempted without the required account configuration.

## Delivery rules

- Keep the runtime dependency set minimal and free/open-source.
- Do not add a feature without tests and user documentation.
- Do not mark a phase complete because files were merely created.
- Prefer small reviewable pull requests over a large rewrite.
- Preserve backward compatibility where practical; document intentional breaking changes.
- Update this roadmap when scope changes, not silently.
