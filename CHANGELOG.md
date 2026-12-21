# Changelog

All notable user-facing changes to Python Beginner Toolkit are documented here.

This project follows Semantic Versioning. The 1.0.0 release establishes the first stable public API and command-line baseline.

## [1.0.0] - 2026-12-22

### Added
- Extended math operations: powers, real roots, percentages, ratios, descriptive statistics, and common 2D/3D geometry.
- Offline unit conversion across temperature, length, mass, volume, area, speed, time, pressure, energy, and digital storage.
- Unicode-aware text processing, strict JSON handling, and CSV inspection/column selection.
- File and directory inspection, streaming SHA-256 duplicate detection, filtered search, and preview-first rename/move operations.
- Read-only system diagnostics for operating system, CPU, memory, disks, and network interfaces.
- Python Learning Lab with lessons, exercises, quizzes, local SQLite progress, preferences, and validated JSON backup/restore.
- Interactive menu, direct CLI commands, explicit tool registry, and the `python-toolkit` console entry point.
- Cross-platform CI, security checks, compatibility validation, and performance smoke checks.

### Security and compatibility
- No mandatory third-party runtime dependencies; application features use the Python standard library.
- Requires Python 3.11 or newer. CI verifies Python 3.11–3.14 on Ubuntu and Windows, plus macOS 15 Intel on Python 3.11.
- Learning Lab checks submitted answers and does not execute arbitrary submitted Python code.
- File mutation is preview-first and requires explicit confirmation. File scans do not follow symbolic links.
- Learning progress and preferences are stored locally without encryption. See [SECURITY.md](SECURITY.md) for the threat model and limitations.

### Packaging
- Stable package metadata and a single version source shared by package metadata and the CLI.
- Wheel and source distribution build and metadata validation in CI.
- MIT licensed.

## Earlier development

Phases 0–9 established the repository architecture, modular core, math, conversion, text, file, system, learning, persistence, security, quality, and compatibility foundations. See [docs/roadmap.md](docs/roadmap.md) for the implementation history.
