# Architecture Overview

**Status:** Proposed baseline for Phase 1  
**Project:** Python Learning Toolkit

## 1. Product direction

A cross-platform, terminal-first collection of useful Python tools with an integrated learning environment. The project should remain useful offline, approachable to beginners, and maintainable as the number of tools grows.

The first release remains a local Python application. A GUI, web service, cloud sync, user accounts, and remote APIs are out of scope unless a later, evidence-based requirement justifies them.

## 2. Architectural style

Use a **modular monolith** packaged as a normal Python distribution.

- One installable application.
- One source package.
- Independent feature modules with clear boundaries.
- Shared infrastructure only where multiple modules genuinely need it.
- No microservices and no network dependency for local features.

The key boundary is between domain logic and interaction. Domain functions should accept values and return values; CLI code should collect input, call those functions, and format output.

## 3. Proposed repository layout

```text
python-beginner-toolkit/
├── src/
│   └── python_toolkit/
│       ├── __init__.py
│       ├── __main__.py
│       ├── core/
│       │   ├── config.py
│       │   ├── errors.py
│       │   └── registry.py
│       ├── cli/
│       │   ├── app.py
│       │   ├── menus.py
│       │   └── output.py
│       ├── modules/
│       │   ├── math_tools/
│       │   ├── conversion/
│       │   ├── text_tools/
│       │   ├── file_tools/
│       │   ├── system_tools/
│       │   └── learning/
│       └── storage/
│           ├── database.py
│           └── repositories/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── docs/
│   ├── architecture/
│   ├── user-guide/
│   └── development/
├── .github/
│   └── workflows/
├── pyproject.toml
├── README.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── .gitignore
```

This is a target layout, not a requirement to create empty packages immediately. A directory should be introduced when its first useful implementation arrives.

## 4. Dependency direction

```text
CLI / entry point
       |
       v
Feature use cases and domain modules
       |
       +------> Core shared contracts
       |
       +------> Storage interfaces (only when persistence is needed)
                         |
                         v
                    SQLite adapter
```

Rules:

1. Domain modules must not import CLI modules.
2. Domain logic must not print or call `input()`.
3. CLI code may depend on domain modules, but not the reverse.
4. Storage is optional for features that do not need persistence.
5. Feature modules should not depend on one another unless a documented use case requires it.
6. Shared helpers belong in `core` only when they are genuinely shared; avoid a dumping-ground utilities module.

## 5. Module responsibilities

| Module | Responsibility |
|---|---|
| `core` | Shared errors, configuration contracts, and explicit tool registration |
| `cli` | Argument parsing, menus, prompts, and presentation |
| `math_tools` | Pure mathematical operations and validation |
| `conversion` | Unit definitions and deterministic conversions |
| `text_tools` | Text, JSON, and CSV transformations |
| `file_tools` | File inspection and controlled filesystem operations |
| `system_tools` | Read-only system diagnostics |
| `learning` | Lessons, exercises, assessment, and progress rules |
| `storage` | SQLite connection management and persistence adapters |

## 6. Technology decisions

| Concern | Decision | Reason |
|---|---|---|
| Language | Python | Existing project language |
| Runtime baseline | Python 3.11+ initially | Modern typing and standard-library features with a practical compatibility window |
| CLI | Standard-library `argparse` initially | No mandatory runtime dependency; adequate for command and subcommand routing |
| Packaging | `pyproject.toml` with setuptools backend | Standard packaging path with broad tooling support |
| Tests | pytest as a development dependency | Readable unit and integration tests |
| Lint/format | Ruff | Fast, consolidated Python quality tooling |
| Type checking | mypy, introduced incrementally | Catch interface and typing mistakes without blocking early development |
| Persistence | SQLite via `sqlite3` | Built into Python; local and offline |
| Documentation | Markdown first; MkDocs when the docs justify a site | Avoid unnecessary tooling before content exists |
| CI | GitHub Actions | Free baseline for a public repository |
| Runtime dependencies | Standard library by default | Keeps installation simple and offline-friendly |

The supported Python range will be validated against actual CI availability before it is treated as a release guarantee. Optional dependencies must be isolated behind optional extras and must never be required for the core CLI.

## 7. Core design contracts

### Domain functions

- Accept explicit inputs.
- Return values or raise documented domain exceptions.
- Do not print, prompt, or read global state.
- Validate boundary conditions.
- Be deterministic unless randomness or time is explicitly part of the operation.

### CLI

- Owns all terminal interaction.
- Converts user input to typed values.
- Displays understandable validation errors.
- Does not duplicate domain calculations.

### Tool registry

Start with explicit registration in code. Each registered tool should expose a stable identifier, display name, description, and callable entry point. Avoid dynamic imports or third-party plugin loading in the first versions.

### Storage

- No database is created until a feature actually needs persistence.
- Database schema changes must be versioned.
- Access should be isolated behind repositories or focused storage functions.
- Tests must use temporary database files or in-memory SQLite.
- Losing or deleting local learning progress must never be a side effect of an unrelated tool.

### File operations

- Read-only inspection is the default.
- Mutating operations must support a dry-run/preview.
- Require explicit confirmation before moving, renaming, overwriting, or deleting.
- Resolve and validate paths carefully; do not follow symlinks blindly.
- Tests must use temporary directories and never target user home directories.

## 8. Quality gates

Every feature must include:

1. Unit tests for normal and boundary cases.
2. Input validation and documented error behavior.
3. Type hints on public functions.
4. Ruff-clean code.
5. Updated user documentation.
6. No new mandatory network service or paid dependency.

Before release, CI should test the declared Python versions on Windows, Ubuntu, and macOS where GitHub-hosted runners support them.

## 9. Non-goals for the initial architecture

- Microservices.
- Plugin marketplace.
- Mandatory GUI or web frontend.
- Cloud accounts and synchronization.
- Mandatory AI or paid APIs.
- Complex event bus or dependency-injection framework.
- Premature abstractions for features that do not exist yet.


## Math Toolkit (Phase 2)

The Math Toolkit keeps calculations in pure functions, separate from CLI parsing and output.

- `arithmetic.py`: finite-number validation, powers, and real nth roots (including odd roots of negative values).
- `percentages.py`: percentage-of, percentage change, and percentage increase/decrease.
- `ratios.py`: integer ratio reduction and proportional splitting of a non-negative total.
- `statistics.py`: mean, median, all tied modes, population/sample variance, and standard deviation.
- `geometry.py`: square, rectangle, circle, triangle, cuboid, sphere, and cylinder measurements.

All dimensions and numeric inputs must be finite. Geometry dimensions cannot be negative. Percentage change rejects a zero baseline. Sample variance requires at least two observations. Floating-point results use Python's standard double-precision `float`; tests compare non-exact results with tolerances. No rounding is applied inside domain functions, so callers retain precision and choose presentation rounding themselves.
