# Python Beginner Toolkit — Version 2 Roadmap

**Product direction:** a comprehensive Python platform for learning, development, and automation, with education as the primary product focus.
**Interfaces:** CLI and GUI over one shared application/domain core.
**Compatibility policy:** preserve v1 behavior and imports wherever practical; breaking changes require a documented migration and deliberate major-version boundary.
**Architecture:** modular monolith; local-first; offline-capable core; standard-library-first runtime; optional integrations isolated behind extras/adapters.

This roadmap is separate from the historical v1 roadmap. Do not rewrite v1 completion history.

## Delivery rules

- Every phase is implemented on feature branches and reviewed through pull requests. Never push development work directly to `main`.
- A phase is complete only after implementation, tests, documentation, security review, and its acceptance gates pass.
- Keep the v1 CLI, package metadata, and documented imports working unless a migration is explicitly approved.
- No mandatory paid service, AI provider, cloud account, or network connection for core features.
- Never execute arbitrary learner-supplied code in the main application process. Static analysis is not a security sandbox.
- File/system automation is preview-first, least-privilege, bounded, and requires explicit confirmation for destructive changes.
- Avoid microservices, plugin marketplaces, and abstractions without a concrete use case.

## Phase 0 — Version 1 assessment and stabilization

**Status: Assessment documented; PyPI account-side gate pending.**

- [x] Inspect repository metadata, package configuration, architecture docs, CLI, registry, module exports, and CI definition.
- [x] Record strengths, risks, compatibility constraints, and current v1 API surfaces.
- [x] Verify latest inspected Phase 11 PR CI run: 10/10 jobs successful.
- [x] Identify the interactive menu registry/dispatch mismatch for correction in Phase 1.
- [ ] Verify package-name ownership on PyPI and TestPyPI using maintainer accounts.
- [ ] Configure GitHub environments and OIDC Trusted Publishers.
- [ ] Publish to TestPyPI and validate a clean install.
- [ ] Publish 1.0.0 to PyPI after TestPyPI and production approval.
- [ ] Verify public `pip install` in a clean environment.

**Exit gate:** v1 API contract frozen; release pipeline and package ownership verified; outstanding external requirements documented rather than guessed.

## Phase 1 — Professional CLI experience

**Status: In progress.**

- [x] Add an interactive menu help shortcut and case-insensitive tool search.
- [x] Add an interactive Learning Lab menu handler so every currently registered menu item has a dispatch action.
- [ ] Run the new interactive CLI regression tests and full CI matrix on the updated PR head.
- [ ] Modularize CLI command groups without changing command semantics.
- Fix the interactive registry/action mismatch and enforce dispatch completeness in tests.
- Add fast, case-insensitive tool/command discovery and contextual help.
- Add consistent terminal presentation: tables, progress, errors, color and no-color modes.
- Respect TTY detection, `NO_COLOR`, redirected output, and accessibility/readability.
- Add localization infrastructure with English and Persian catalogs, Unicode-safe output, RTL-aware presentation where terminal support permits, and clear fallback behavior.
- Add interactive onboarding and command examples.
- Keep rich terminal libraries optional; plain CLI must work without them.

**Exit gate:** legacy commands and scripts pass regression tests; interactive menu cannot advertise an unhandled action; Persian/English smoke tests pass.

## Phase 2 — Learning Lab expansion

- Expand curriculum from beginner through advanced Python.
- Add prerequisite-aware learning paths, milestones, projects, and review intervals.
- Add richer exercise types and adaptive question selection based on demonstrated mastery.
- Add progress, streaks, points, badges, and local learning analytics with user-controlled persistence.
- Add project rubrics and deterministic assessment.
- Introduce code exercises in safe stages: static AST checks and constrained structural checks first.
- Do not use `eval`, `exec`, unrestricted subprocesses, or in-process execution for submitted code. Any future executable evaluator requires a separately reviewed sandbox design, resource limits, filesystem/network isolation, and an explicit opt-in.
- Keep all lesson content and assessment usable offline.

**Exit gate:** curriculum coverage documented; adaptive behavior deterministic and tested; all learner input treated as untrusted; no unsafe code execution path.

## Phase 3 — Developer Toolkit

- Read-only Git repository status, history, diff summaries, and branch inspection.
- GitHub integration through official CLI/API with explicit user authorization and least-privilege scopes.
- Python source inspection: syntax errors, AST-based checks, complexity/readability hints, and project conventions.
- Project structure analysis and project scaffolding with preview.
- Regex tester with timeout/size bounds where a safe timeout mechanism is available; warn about catastrophic backtracking.
- Virtual environment discovery and creation; never silently delete or overwrite environments.
- JSON/YAML/XML inspection and validation; YAML parser remains an optional extra.
- Dependency inventory, compatibility checks, and safe update previews; no silent package installation or mutation.

**Exit gate:** tools operate on explicit paths/repositories, default to read-only, and have tests for malformed inputs, symlinks, permissions, and platform differences.

## Phase 4 — Automation Toolkit

- Batch file processing with dry-run previews and explicit apply.
- Folder rules and bounded watch operations; no always-running background daemon by default.
- Local scheduling adapters with OS-specific documentation and clear ownership of scheduled tasks.
- Data transformation pipelines with streaming and size limits.
- Reusable report templates and scheduled local reports.
- Backup/restore with manifests, checksums, atomic writes, and restore previews.
- Safe cancellation, logs, and recovery behavior for interrupted operations.

**Exit gate:** idempotency, cancellation, rollback/recovery, path safety, and cross-platform behavior are tested. Destructive operations always require explicit approval.

## Phase 5 — Extensible architecture and public API

- Publish a stable application/domain API with typed contracts and semantic-versioning policy.
- Define tool metadata, input/output schemas, capability declarations, permissions, and error contracts.
- Add explicit built-in tool registration and controlled third-party registration.
- Begin with declarative metadata and allowlisted entry points; do not import or execute arbitrary plugin code merely because it is installed.
- Require explicit enablement, version constraints, provenance, and permission review for extensions.
- Version capability contracts and provide deprecation windows.
- Document API stability tiers: stable public API, provisional API, and internal implementation.

**Exit gate:** API compatibility tests, plugin threat model, permission model, and migration policy are approved.

## Phase 6 — GUI

- Build a desktop GUI over the same application/domain use cases as the CLI.
- Start with a cross-platform, low-dependency prototype; select the final GUI toolkit only after Windows/macOS/Linux packaging and accessibility prototypes.
- Dashboard, tool catalogue, search, settings, file workflows, Learning Lab, and progress views.
- Responsive layouts for common desktop sizes; keyboard navigation, screen-reader semantics, scalable text, and high-contrast support.
- Localization and Persian RTL support across navigation, forms, tables, and mixed-direction code/text.
- Keep GUI optional so CLI-only installations remain lightweight.
- GUI must not duplicate business logic or bypass CLI/core validation and safety rules.

**Exit gate:** GUI and CLI parity for supported use cases; automated UI smoke tests and manual accessibility checks pass on all supported operating systems.

## Phase 7 — Optional AI capabilities

- Provider-neutral assistant interface with explicit adapters.
- Explain code and Python errors, propose debugging steps, and recommend exercises.
- User-supplied credentials only; never bundle secrets or transmit source code without explicit consent.
- No provider is mandatory; local/offline workflows remain fully usable.
- Redact secrets and sensitive paths from prompts/logs where possible.
- Show what context is sent, provide a confirmation step, and handle provider failures/rate limits.
- Keep AI suggestions advisory; never execute generated code automatically.

**Exit gate:** privacy review, provider contract tests, opt-in controls, secret-handling review, and deterministic fallback behavior.

## Phase 8 — Quality, security, and v2 release

- Full Windows, macOS Intel/Apple Silicon where runners are available, and Linux test matrix.
- Supported Python-version matrix aligned with actual CI and GUI dependencies.
- Unit, integration, CLI, GUI, accessibility, packaging, and upgrade/migration tests.
- Security review for file operations, plugins, GitHub tokens, local scheduling, backups, AI data flows, and learner submissions.
- Dependency/license audit and reproducible release build.
- Performance and resource-usage budgets for large files and learning datasets.
- Complete English/Persian docs, migration guide, API reference, threat model, and support policy.
- TestPyPI first; production PyPI only after clean install, provenance, and approval checks.
- GitHub Release with wheel/sdist and verified checksums/provenance.
- Publish v2.0.0 only after all acceptance criteria pass; retain v1 compatibility or provide a tested migration path.

**Exit gate:** all required CI jobs green on the release commit; no unresolved critical/high security findings; clean install and upgrade tests pass; release artifacts and migration docs verified.

## Architecture decisions to preserve

1. One modular monolith and one shared domain/application core.
2. CLI and GUI are adapters, not separate implementations.
3. Local-first and offline-capable baseline.
4. Standard library by default; optional extras for terminal styling, GUI, YAML, and AI integrations.
5. Explicit, typed contracts and stable API boundaries.
6. No arbitrary code execution, no silent destructive file actions, no hidden network behavior.
7. Small PRs, feature branches, reviewable migrations, and no direct development commits to `main`.
