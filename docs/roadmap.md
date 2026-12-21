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

- Establish `src/python_toolkit` package.
- Move current features into domain functions and CLI adapters without losing behavior.
- Add package entry point and `pyproject.toml`.
- Add pytest, Ruff, and an initial type-checking configuration.
- Add unit tests for all preserved features and CLI integration tests.
- Add GitHub Actions CI.
- Add basic contributor and development instructions.
- Acceptance: install in an isolated environment, invoke the CLI, pass tests and lint on the declared Python baseline.

## Phase 2 — Math Toolkit

- Four-operation calculator as pure operations.
- Powers, roots, percentages, ratios, and common statistics.
- Geometry area, perimeter, surface area, and volume.
- Explicit numeric-domain validation and clear precision policy.
- Acceptance: documented formulas and comprehensive boundary tests.

## Phase 3 — Conversion Toolkit

- Temperature, length, mass, volume, area, speed, time, pressure, energy, and digital storage units.
- Central unit definitions and conversion validation.
- Currency conversion only as an optional online feature, with source, timestamp, and stale-rate warnings.
- Acceptance: deterministic offline conversions; network currency support is optional and never blocks core functionality.

## Phase 4 — Text Toolkit

- Text statistics, normalization, search, replacement, and comparison.
- JSON validation/formatting and CSV inspection/transformation.
- Unicode-aware behavior and tests for multilingual text.
- Acceptance: pure transformation functions and safe handling of large or malformed inputs.

## Phase 5 — File Toolkit

- File and directory inspection, size reports, duplicate detection, and hashing.
- Search and filtering by name, extension, and size.
- Optional organization operations with preview and confirmation.
- Acceptance: tests run only in temporary directories; destructive actions cannot run silently.

## Phase 6 — System Toolkit

- Read-only OS, CPU, memory, disk, and network diagnostics.
- Standard-library implementation first; optional platform-specific data sources only where necessary.
- Clear unsupported-platform behavior.
- Acceptance: graceful behavior across Windows, Linux, and macOS CI.

## Phase 7 — Python Learning Lab

- Structured beginner-to-intermediate lessons.
- Exercises, quizzes, and answer validation.
- Progress model and learning paths.
- No execution of arbitrary submitted code in the main process.
- Acceptance: curriculum content reviewed, assessment logic tested, and unsafe code execution explicitly out of scope unless a secure sandbox is designed later.

## Phase 8 — Persistence and user experience

- SQLite schema and migrations.
- Local preferences and learning progress.
- Searchable tool catalogue and consistent CLI help.
- Exportable progress/report data.
- Acceptance: migrations tested; data remains local; features without persistence continue to work without a database.

## Phase 9 — Quality, security, and compatibility

- Full unit, integration, and CLI regression suite.
- Static analysis, typing, dependency audit, and security review.
- Cross-platform CI and edge-case testing.
- Performance checks for file and text operations.
- Acceptance: all required checks pass and documented known limitations remain.

## Phase 10 — Version 1.0 release

- Complete installation and user documentation.
- Contribution and security policies.
- Confirm license and package metadata.
- Build and validate distribution artifacts.
- Publish GitHub release and tag.
- Publish to PyPI only after package identity, ownership, and release credentials are safely configured.
- Acceptance: clean installation from built artifacts and reproducible release instructions.

## Delivery rules

- Keep the runtime dependency set minimal and free/open-source.
- Do not add a feature without tests and user documentation.
- Do not mark a phase complete because files were merely created.
- Prefer small reviewable pull requests over a large rewrite.
- Preserve backward compatibility where practical; document intentional breaking changes.
- Update this roadmap when scope changes, not silently.
