# Version 2 maintainer actions

This document separates actions that require the repository/package owner's authenticated account from implementation and verification work performed in the repository.

**Do not publish or create a release tag until Phase 8's release gate is explicitly approved.** Never paste passwords, recovery codes, API tokens, or 2FA codes into an issue, pull request, commit, or chat.

## Responsibility split

| Work | Responsible party | What happens |
|---|---|---|
| Product code, tests, docs, CI fixes, security review, release workflow | Development agent | Implement on the v2 branch, test in GitHub Actions, report evidence and blockers. |
| PyPI and TestPyPI account access | Repository owner | Sign in, verify email, enable account 2FA, and confirm control of the package namespace. |
| Trusted Publisher registration | Repository owner, guided by the development agent | Add the exact GitHub repository/workflow/environment trust relationship in both package indexes. |
| GitHub Environments and protection rules | Repository owner | Create environments and set production approval/restrictions in repository settings. |
| Real-device GUI and assistive-technology acceptance | Owner/testers; agent supplies test plan and fixes defects | Launch the app on supported computers and verify keyboard, screen reader, scaling, contrast, RTL and language behavior. |
| Final release approval and merge | Repository owner | Review reports, approve the release, then merge and publish only after all gates pass. |

## Owner actions: package publishing setup

These steps are account-side and cannot safely be performed by an agent without the owner signing in. The agent can prepare and validate the workflow, but must not ask for account credentials.

### 1. Confirm package namespace ownership

1. Sign in to [PyPI](https://pypi.org/account/login/) and [TestPyPI](https://test.pypi.org/account/login/). TestPyPI is a separate account system.
2. Verify the email address and enable two-factor authentication on both accounts.
3. Check whether python-beginner-toolkit already exists on each index and whether your account owns it.
4. If the project exists, use its project-level Publishing settings. If it does not exist, use the account-level pending-publisher setup.
5. A pending publisher does not reserve the package name; another publisher can claim the name before the first successful upload.

Do not create a new project with a different spelling or upload an experimental package to the production index.

### 2. Create GitHub deployment environments

In the repository, open Settings → Environments → New environment and create these exact names:

- testpypi
- pypi

For pypi, configure required reviewers/manual approval and restrict deployments to the main branch. The workflow separately verifies that the selected version tag points to a commit reachable from main. Use a second trusted reviewer when possible; if you are the sole maintainer, check GitHub's self-approval rules before relying on this gate. Keep TestPyPI and production approvals separate. Do not add PyPI API tokens as GitHub secrets; the workflow uses OIDC Trusted Publishing.

### 3. Register Trusted Publishers

The exact workflow filename is pypi-publish.yml. Register the Trusted Publishers only after this hardened workflow has been merged to main and the development agent confirms the account-side gate is ready.

For each index, configure a GitHub Actions Trusted Publisher with:

| Field | Value |
|---|---|
| Owner | arazshirafkan |
| Repository | python-beginner-toolkit |
| Workflow filename | pypi-publish.yml |
| Environment | testpypi on TestPyPI; pypi on PyPI |
| Project name | python-beginner-toolkit |

- Existing project: open that project's Publishing settings.
- New project: use account-level Publishing to create a pending publisher.

The owner/repository/workflow/environment values must match exactly. A mismatch prevents OIDC authentication; an overly broad or incorrect trust relationship can grant the wrong workflow permission to publish.

### 4. Report completion without sharing secrets

After configuration, report only:
- PyPI account verified: yes/no
- TestPyPI account verified: yes/no
- Package namespace ownership confirmed: yes/no
- GitHub testpypi environment created: yes/no
- GitHub pypi environment created with manual approval: yes/no
- Trusted Publisher registered on both indexes: yes/no

Do not send screenshots containing private account details or any credentials. The agent can then run a non-production TestPyPI validation after the release workflow and all quality gates are ready.

## Optional local GitHub CLI setup

The Developer Toolkit's GitHub metadata command is read-only and uses the official GitHub CLI. It does not need to be configured for the package publishing workflow.

1. Install GitHub CLI from [cli.github.com](https://cli.github.com/).
2. Run gh auth login in a terminal and complete GitHub's browser-based sign-in.
3. In a repository directory, run python -m python_toolkit dev github .

The toolkit never asks for or stores your GitHub token. The GitHub CLI owns authentication and token storage.

## Owner acceptance tests

These are hands-on acceptance checks, not implementation tasks:

1. On Windows, macOS, and Linux, install the built package in a clean virtual environment and launch the CLI and GUI.
2. In the GUI, navigate every screen using only the keyboard. Confirm focus order, visible focus, dialogs, scalable text, and high-contrast behavior.
3. Use a screen reader available on the platform (for example NVDA on Windows or VoiceOver on macOS) to verify names, roles, values, state changes, errors, and quiz feedback.
4. Switch English/Persian. Verify right-to-left layout, mixed Persian/Latin text, numbers, punctuation, code blocks, and command examples.
5. Confirm the application works offline for all core non-AI features and that no AI context leaves the device without an explicit per-request consent action.
6. Verify file operations show a preview and require confirmation before changes. Test backup verification and restore only against disposable test data.

Record OS/version, screen reader/version, test case, result, and a short reproduction for each failure. The development agent is responsible for fixing reported defects and rerunning automated CI.

## What the development agent must finish before asking for owner actions

- [x] Prepare the release workflow with a main-branch dispatch guard, main-ancestry and tag/version checks, build/publish job separation, pinned actions, immutable artifacts, checksum verification, OIDC only in the publish job, and post-publish install smoke tests.
- [x] Configure the TestPyPI workflow path to use OIDC with id-token: write and the testpypi environment.
- [x] Require a matching version tag reachable from main, use the pypi environment, and rely on owner-configured manual approval.
- Build once, pass the same immutable artifacts from build to publish, validate metadata/checksums, and avoid rebuilding different artifacts for production.
- Run full CI, security/dependency/license review, clean install/upgrade tests, and migration checks.
- Provide the exact workflow filename and values for the Trusted Publisher form.
- Keep production release disabled until the owner explicitly approves the final report.

## Reference documentation

- [PyPI: Adding a Trusted Publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)
- [PyPI: Publishing with a Trusted Publisher](https://docs.pypi.org/trusted-publishers/using-a-publisher/)
- [Python Packaging User Guide: GitHub Actions publishing](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/)
- [GitHub: Configuring OIDC in PyPI](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-pypi)
