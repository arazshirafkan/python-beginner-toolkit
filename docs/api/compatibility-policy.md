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

- `python_toolkit.modules.learning`: lessons, exercises, deterministic assessment, prerequisite filtering, adaptive review scheduling, guided project briefs/rubrics, learning analytics, and `ProgressStore` review-state persistence.
- `python_toolkit.cli`: `available_languages`, `translate`, `color_enabled`, and `style_text`.
- `python_toolkit.modules.developer`: AST-only source inspection, dependency inventory, and offline installed-environment compatibility reports.
- `python_toolkit.modules.automation`: bounded CSV profiling, batch rename, checksummed backup/restore, interval schedule calculations, folder snapshots/change detection, and fixed read-only pipelines.
- `python_toolkit.modules.ai`: provider-neutral request/response contracts, consent-enforcing service boundary, Gemini adapter, and exact context-preview API.
- `python_toolkit.core.extensions`: metadata-only extension manifests, explicit permission-gated registration, and Ed25519 signature verification through the optional `crypto` extra.
- `python_toolkit.core.contracts`: versioned tool input/output schemas, permission declarations, standardized results, minimum MAJOR.MINOR API compatibility negotiation, and explicit deprecation/removal notices.

These exports are supported API additions. Internal implementation modules and private names remain unsupported unless explicitly documented.

## Stability tiers

1. **Stable:** documented package exports, console entry point, module entry point, and documented CLI commands.
2. **Provisional:** newly introduced GUI, automation, developer-tool, and extension contracts until their phase exit gates pass.
3. **Internal:** underscored names, CLI parser internals, storage schema implementation details, and unexported modules.

## Compatibility rules

- Additive changes are preferred.
- Existing CLI commands and stable imports must retain behavior within a major version.
- Deprecations require `deprecated_since` and `removal_in` metadata, a replacement hint where available, a release note, and at least one minor-release migration window when feasible. The contract helper reports when the removal version has been reached; it does not automatically remove or disable a tool.
- Breaking changes require a major version, a migration guide, and explicit tests for the supported upgrade path.
- SQLite schema changes require forward migrations and backup/restore tests. Never silently discard user progress.
- Public API compatibility tests are part of CI.

## Safety boundary

Learning answer assessment compares submitted values as data. It does not execute learner source code. Any future executable-code evaluation feature is out of scope until a separately reviewed sandbox design can guarantee process, filesystem, network, CPU, memory, and time isolation.
