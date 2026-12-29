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

**Status: v1 assessment and hardened OIDC release workflow prepared; package ownership, GitHub environments, and Trusted Publisher registration remain owner-side gates.**

- [x] Inspect repository metadata, package configuration, architecture docs, CLI, registry, module exports, and CI definition.
- [x] Record strengths, risks, compatibility constraints, and current v1 API surfaces.
- [x] Verify latest inspected Phase 11 PR CI run: 10/10 jobs successful.
- [x] Identify the interactive menu registry/dispatch mismatch for correction in Phase 1.
- [x] Prepare a separate build/publish workflow using OIDC, a main-branch dispatch guard, tag-to-version and main-ancestry validation, pinned actions, immutable artifacts, checksums, and post-publish install verification.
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
- [x] Fix the interactive Learning Lab menu dispatch defect and add a regression test.
- [x] Add interactive tool search and help shortcuts.
- [x] Register Developer and Automation tools in the catalogue and enforce menu dispatch coverage with a regression test.
- [x] Add dependency-free English/Persian message catalogues with fallback behavior.
- [x] Add dependency-free terminal color helpers honoring TTY, `NO_COLOR`, `FORCE_COLOR`, and `TERM=dumb`.
- [x] Wire language and color preferences into the interactive menu using `--language` and `--color`.
- [x] Move argument parser construction into its own CLI module.
- [x] Apply Unicode bidirectional isolation per output line to direct commands when `--language fa` is selected.
- [ ] Translate every direct-command message/help string and wire consistent color helpers through all output paths.
- [ ] Add consistent tables, progress output, accessibility/readability checks, and interactive onboarding.
- [ ] Complete Persian terminal RTL behavior and bilingual smoke tests.
- [x] Keep rich terminal libraries optional; the new helpers use only the standard library.

**Exit gate:** legacy commands and scripts pass regression tests; interactive menu cannot advertise an unhandled action; Persian/English smoke tests pass.

## Phase 2 — Learning Lab expansion

**Status: Curriculum, persistent per-exercise adaptive recommendations, deterministic review scheduling, and guided-project briefs implemented; advanced engagement and bilingual content remain.**

- [x] Expand the curriculum from 9 to 17 lessons, covering classes, comprehensions, file I/O, testing, typing, context managers, asyncio, and packaging.
- [x] Add prerequisite-aware progression for the new intermediate and advanced lessons.
- [x] Add regression coverage for advanced lesson assessment and prerequisite gating.
- [x] Keep answer assessment deterministic and data-only; no submitted source code is executed.
- [x] Add prerequisite-gated guided project briefs, deliverables, and bounded scoring rubrics.
- [x] Add bounded local project submission storage, feedback history, and rubric-reviewed submission records (metadata only; no source execution or upload).\n- [x] Expose project submission, review, and listing workflows through the CLI.\n- [x] Document local submission storage and safe artifact-reference behavior.\n- [ ] Add richer project views and learner-facing project feedback navigation.
- [x] Add deterministic SM-2-style spaced review with bounded intervals, lapse reset, due-card selection, and local SQLite-settings persistence.
- [x] Add deterministic mastery-weighted exercise selection from caller-supplied per-exercise performance counts.
- [x] Persist per-exercise performance history in local settings and feed it into deterministic CLI/API recommendations.
- [x] Add local learning analytics for completion, attempts, best scores, mastery, and lessons to revisit.
- [ ] Add optional points, badges, streaks, and richer user-controlled analytics.
- [ ] Add constrained AST-based code exercise evaluation with explicit rubrics.
- [ ] Complete bilingual lesson content and accessible curriculum navigation.
- Do not use `eval`, `exec`, unrestricted subprocesses, or in-process execution for submitted code. Any future executable evaluator requires a separately reviewed sandbox design, resource limits, filesystem/network isolation, and an explicit opt-in.
- Keep all lesson content and assessment usable offline.

**Exit gate:** curriculum coverage documented; adaptive behavior deterministic and tested; all learner input treated as untrusted; no unsafe code execution path.

## Phase 3 — Developer Toolkit

**Status: Read-only Python/Git/GitHub inspection, bounded regex, preview-first scaffolding, dependency inventory, offline lockfile auditing, and opt-in binary-only resolver previews implemented; broader ecosystem checks remain.**

- [x] Add AST-based Python source inspection without importing or executing source.
- [x] Add bounded source-size checks and syntax-error reporting.
- [x] Add read-only project structure analysis with symlink and generated-directory exclusions.
- [x] Add bounded virtual environment discovery without modifying environments.
- [x] Add XML inspection with DTD/entity declarations rejected and bounded YAML parsing via an optional safe-loader extra.
- [x] Add read-only local Git repository inspection for branch, staged/unstaged/untracked changes, and recent commit summaries; no fetch, push, or network access.
- [x] Expose `dev inspect`, `dev tree`, `dev venvs`, `dev xml`, and `dev yaml` CLI commands.
- [x] Add read-only Git repository status, recent history, and branch inspection. Diff summaries and upstream/ahead-behind reporting remain future enhancements.
- [x] Add read-only GitHub repository metadata inspection through the official GitHub CLI; it uses gh's own authentication and accepts no arbitrary command arguments.
- [ ] Add complexity/readability hints and project convention checks.
- [x] Add fixed script/package/CLI project scaffolds with preview, explicit confirmation, stale-plan checks, and no-overwrite creation.
- [x] Add a regex tester with strict input bounds, match limits, and a 50 ms timeout using the optional regex extra.
- [ ] Add virtual environment discovery and creation; never silently delete or overwrite environments.
- [ ] Add JSON/YAML/XML inspection and validation; YAML parser remains an optional extra.
- [x] Add static dependency inventory for PEP 621/Poetry metadata and requirements files, Python constraints, optional groups, lockfile presence, and duplicate declarations.
- [x] Expose dependency inventory through the CLI.
- [x] Add offline installed-environment compatibility checks for PEP 440 constraints and Python version requirements, including common Poetry caret/tilde ranges.
- [x] Add offline lockfile inventory and dependency-graph auditing for uv, Poetry, PDM, and Pipenv lockfiles, including unresolved edges and duplicate normalized package names.
- [x] Add an explicit opt-in pip dry-run resolution preview using only the public PyPI index and binary wheels, with strict direct-source/requirements-option rejection, bounded timeout/report size, and no package installation or build-backend execution.
- [ ] Add broader ecosystem-specific resolver support and cross-platform compatibility matrices; the current preview resolves for the active interpreter/platform only.
- [ ] Add richer update-difference reports and safe update previews; no silent package installation or mutation.

**Exit gate:** tools operate on explicit paths/repositories, default to read-only, and have tests for malformed inputs, symlinks, permissions, and platform differences.

## Phase 4 — Automation Toolkit

**Status: CSV profiling, safe rename/backup/restore, bounded interval scheduling, folder snapshots/change detection, persistent polling-state recovery, and fixed read-only pipelines implemented; OS scheduler integration and continuous watcher orchestration remain.**

- [x] Add streaming CSV profiling with file-size and row-count limits.
- [x] Add non-recursive batch-rename previews; preview never mutates files.
- [x] Add confirmed batch-rename apply with preflight collision checks and rollback.
- [x] Expose separate preview and explicit-confirmation apply CLI commands.
- [x] Add ZIP backup creation requiring explicit confirmation.
- [x] Add backup manifests with SHA-256 checksums and bounded file/size limits.
- [x] Add restore-archive validation and path-traversal/tamper detection without extraction.
- [x] Expose CSV profile, rename preview, backup, and backup verification CLI commands.
- [x] Add explicit batch-rename apply with collision-safe rollback.
- [x] Add bounded symlink-free folder snapshots and created/modified/deleted change detection; truncated snapshots are rejected.
- [x] Add an atomic persistent watch-state store with bounded schema validation, path-traversal rejection, and restart recovery; polling is still caller-driven.
- [x] Add a bounded interval schedule calculation primitive that advances without drift.
- [ ] Add local scheduling adapters with OS-specific documentation and clear ownership of scheduled tasks.
- [x] Add fixed read-only pipeline steps for file hashing, CSV profiling, and Python AST inspection; arbitrary shell/code execution is rejected.
- [ ] Add streaming transformation steps and reusable report templates.
- [x] Add verified restore execution with preflight collision checks, explicit confirmation, streaming checksum verification, no-overwrite publication, and rollback.
- [ ] Add safe cancellation, logs, and recovery behavior for interrupted operations.

**Exit gate:** idempotency, cancellation, rollback/recovery, path safety, and cross-platform behavior are tested. Destructive operations always require explicit approval.

## Phase 5 — Extensible architecture and public API

**Status: Versioned contracts, minor-version compatibility negotiation, metadata-only registry, and Ed25519 trust verification implemented; deprecation tooling and full threat-model approval remain.**

- [x] Define explicit Learning Lab package exports and compatibility tests.
- [x] Define CLI presentation/localization package exports.
- [x] Document stable, provisional, and internal API tiers and migration rules.
- [x] Add version/category/capability/permission/confirmation metadata to tool definitions.
- [x] Add metadata-only extension manifests with API-version validation and explicit enablement/permission grants.
- [x] Ensure extension registration never imports or executes third-party code.
- [x] Add public AST inspection, automation, and AI request/response contracts with compatibility documentation.
- [x] Add versioned input/output parameter schemas, permission declarations, and standardized success/error result contracts.
- [x] Add Ed25519 detached-signature verification, local trusted-key allowlist, key revocation, tamper detection, and explicit trust decisions.
- [x] Add minimum MAJOR.MINOR API compatibility negotiation for tool contracts.
- [x] Add tool deprecation/removal metadata and version-aware notices without automatic removal.
- [ ] Add key lifecycle UX and full plugin threat-model approval.
- [ ] Add API compatibility checks across supported Python versions.

**Exit gate:** API compatibility tests, plugin threat model, permission model, and migration policy are approved.

## Phase 6 — GUI

**Status: Initial optional desktop GUI with keyboard shortcuts and a high-contrast toggle implemented; screen-reader semantics and platform validation pending.**

- [x] Add a Tkinter GUI adapter that imports GUI dependencies only when launched.
- [x] Add a dashboard with tool/lesson counts and local-data explanation.
- [x] Add searchable tool catalogue backed by the shared tool registry.
- [x] Add Learning Lab lesson browsing and safe answer assessment backed by the shared domain modules and SQLite store.
- [x] Add English/Persian UI labels and basic right-aligned layout for Persian.
- [x] Add `python-toolkit-gui` and `python -m python_toolkit.gui` launchers.
- [ ] Add settings, file workflows, full progress analytics, and project views.
- [ ] Validate Windows/macOS/Linux GUI packaging and Tk availability.
- [x] Add keyboard shortcuts for primary pages and search, plus a high-contrast mode toggle.
- [ ] Complete keyboard traversal audit, screen-reader semantics, scalable text, and verified contrast ratios.
- [ ] Complete Persian RTL behavior and mixed-direction code/text handling.
- [ ] Add automated UI smoke tests and manual accessibility checks.
- Keep GUI optional so CLI-only installations remain lightweight.
- GUI must not duplicate business logic or bypass CLI/core validation and safety rules.

**Exit gate:** GUI and CLI parity for supported use cases; automated UI smoke tests and manual accessibility checks pass on all supported operating systems.

## Phase 7 — Optional AI capabilities

**Status: Consent-first provider contract and optional Gemini HTTPS adapter implemented; live credentialed integration and external privacy acceptance remain unverified.**

- [x] Define provider-neutral request, response, and adapter contracts.
- [x] Restrict supported tasks to code explanation, error explanation, debugging guidance, and exercise suggestions.
- [x] Require explicit per-request consent before a provider can receive context.
- [x] Require caller-supplied credentials for each request; the service does not persist credentials.
- [x] Bound prompt, context, and response sizes and verify provider identity.
- [x] Implement optional Gemini generateContent adapter using HTTPS, caller-supplied key header, bounded payload/response, timeout, and sanitized diagnostics.
- [ ] Run a live Gemini smoke test with an owner-supplied credential and validate provider account settings.
- [x] Expose an exact prompt/context preview API and require explicit consent before network transfer.
- [ ] Integrate preview and confirmation into GUI before transmission.
- [x] Add mocked-network adapter tests for success, consent denial, and sanitized network failure.
- [ ] Add provider rate-limit/backoff handling and sandbox/live contract tests.
- [ ] Keep AI suggestions advisory; never execute generated code automatically.
- No provider is mandatory; local/offline workflows remain fully usable.

**Exit gate:** privacy review, provider contract tests, opt-in controls, secret-handling review, and deterministic fallback behavior.

## Phase 8 — Quality, security, and v2 release

**Status: Earlier baseline passed the full CI matrix (10/10 jobs, 343 tests); latest branch head has not yet passed CI, and release readiness remains blocked by unfinished product phases, platform/accessibility review, and external PyPI setup.**

- [x] Add focused unit/integration coverage for new learning, presentation, developer, automation, extension, AI-contract, and GUI-import behavior.
- [x] Run Ruff, strict mypy, all pytest tests, Bandit, pip-audit, package build, and wheel/sdist clean-install checks on an earlier validated PR head (343 tests passed).
- [ ] Re-run all quality gates on the final v2 branch head after the latest feature and typing fixes.
- [x] Inspect first v2 CI attempt and identify/fix its Ruff E501 and unused-import failures.
- [x] Re-run CI after corrective commits and resolve the discovered Ruff B009 findings and five test-fixture failures (escaped newlines and ANSI escape assertion). The fixes were verified by the successful full run. The local Git inspection addition also passed the full matrix.
- [x] Full Windows, macOS Intel, and Linux test matrix. Apple Silicon runners are not part of the current matrix.
- [x] Supported Python 3.11–3.14 matrix aligned with actual CI; the GUI import smoke test passes, while GUI runtime/accessibility validation remains open.
- [ ] GUI, accessibility, packaging, and upgrade/migration tests on supported operating systems.
- [ ] Security review for file operations, plugins, GitHub tokens, local scheduling, backups, AI data flows, and learner submissions.
- [ ] Dependency/license audit and reproducible release build.
- [ ] Performance and resource-usage budgets for large files and learning datasets.
- [ ] Complete English/Persian docs, migration guide, API reference, threat model, and support policy.
- [ ] TestPyPI first; production PyPI only after clean install, provenance, and approval checks.
- [ ] GitHub Release with wheel/sdist and verified checksums/provenance.
- [ ] Publish v2.0.0 only after all acceptance criteria pass; retain v1 compatibility or provide a tested migration path.

**Exit gate:** all required CI jobs green on the release commit; no unresolved critical/high security findings; clean install and upgrade tests pass; release artifacts and migration docs verified.

## Architecture decisions to preserve

1. One modular monolith and one shared domain/application core.
2. CLI and GUI are adapters, not separate implementations.
3. Local-first and offline-capable baseline.
4. Standard library by default; optional extras for terminal styling, GUI, YAML, and AI integrations.
5. Explicit, typed contracts and stable API boundaries.
6. No arbitrary code execution, no silent destructive file actions, no hidden network behavior.
7. Small PRs, feature branches, reviewable migrations, and no direct development commits to `main`.
