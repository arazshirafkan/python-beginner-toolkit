# Public API and compatibility policy

## Version 1 compatibility baseline

The following interfaces are treated as the v1 compatibility baseline:

- Distribution name: `python-beginner-toolkit`.
- Import package: `python_toolkit`.
- Version attribute: `python_toolkit.__version__`.
- Console command: `python-toolkit`.
- Module command: `python -m python_toolkit`.
- Existing documented CLI command names and argument behavior.
- Explicit exports in the `math_tools`, `conversion`, `text_tools`, and `system_tools` package initializers.

The source-checkout launcher `python main.py` remains a compatibility convenience, not the preferred installed interface.

## Version 2 additions

The following package-level interfaces are explicitly exported:

- `python_toolkit.modules.learning`: lessons, exercises, assessment result types, curriculum lookup, prerequisite filtering, deterministic answer assessment, progress model, and `ProgressStore`.
- `python_toolkit.cli`: `available_languages`, `translate`, `color_enabled`, and `style_text`.
- `python_toolkit.modules.developer`: AST-only source inspection and bounded project structure reports.
- `python_toolkit.modules.automation`: bounded CSV profiling, batch rename previews, explicit-confirmation backup creation, and backup integrity previews.
- `python_toolkit.modules.ai`: provider-neutral request/response contracts and consent-enforcing service boundary.
- `python_toolkit.core.extensions`: metadata-only extension manifests and explicit permission-gated registration.
- `python_toolkit.core.contracts`: versioned tool input/output schemas, permission declarations, and standardized results.

These exports are supported API additions. Internal implementation modules and private names remain unsupported unless explicitly documented.

## Stability tiers

1. **Stable:** documented package exports, console entry point, module entry point, and documented CLI commands.
2. **Provisional:** newly introduced GUI, automation, developer-tool, and extension contracts until their phase exit gates pass.
3. **Internal:** underscored names, CLI parser internals, storage schema implementation details, and unexported modules.

## Compatibility rules

- Additive changes are preferred.
- Existing CLI commands and stable imports must retain behavior within a major version.
- Deprecations require a warning, release note, and at least one minor-release migration window when feasible.
- Breaking changes require a major version, a migration guide, and explicit tests for the supported upgrade path.
- SQLite schema changes require forward migrations and backup/restore tests. Never silently discard user progress.
- Public API compatibility tests are part of CI.

## Safety boundary

Learning answer assessment compares submitted values as data. It does not execute learner source code. Any future executable-code evaluation feature is out of scope until a separately reviewed sandbox design can guarantee process, filesystem, network, CPU, memory, and time isolation.
