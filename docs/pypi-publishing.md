# Publishing to PyPI

This guide covers the first public package-index release of Python Beginner Toolkit. GitHub Releases and PyPI are separate distribution channels.

## Security model

Use PyPI Trusted Publishing with GitHub Actions OIDC. Do not create a long-lived API token, add credentials to GitHub Secrets, or commit credentials to the repository. The publishing job requests only the short-lived OIDC identity it needs.

The workflow is `.github/workflows/pypi-publish.yml`. It is manually triggered from `main`, checks that the selected version tag points to a commit reachable from `main`, verifies the tag matches the package version, builds distributions once, validates them, records SHA-256 checksums, and publishes those same immutable artifacts. Only the publishing job receives OIDC permission. The production `pypi` environment must require manual approval.

## One-time account setup

The package name in `pyproject.toml` is `python-beginner-toolkit`. First confirm that this name is available and that you control the corresponding project on both package indexes. If the name is already owned by someone else, stop; do not attempt to publish under it. Choose a new name and update package metadata before proceeding.

Create these GitHub Actions environments in the repository settings:

- `testpypi`: no required reviewer is needed for the initial test upload.
- `pypi`: add a required reviewer so every production publication requires explicit approval.

Register a GitHub Actions Trusted Publisher on TestPyPI at <https://test.pypi.org/manage/account/publishing/> with these exact values:

| Setting | Value |
| --- | --- |
| Project name | `python-beginner-toolkit` |
| Owner | `arazshirafkan` |
| Repository | `python-beginner-toolkit` |
| Workflow name | `pypi-publish.yml` |
| Environment | `testpypi` |

Then register the corresponding publisher on PyPI at <https://pypi.org/manage/account/publishing/> using the same owner, repository, and workflow, but set the environment to `pypi`.

If the project does not exist yet, register the publisher as a pending publisher for the intended project name. The first successful trusted publication can create the project. TestPyPI and PyPI have separate accounts and project namespaces.

## Test publication first

1. Open the repository's Actions tab and select **Publish to Python Package Index**.
2. Run the workflow from `main`.
3. Select target `testpypi` and enter the approved release tag. The tag must already exist and match the package version.
4. Wait for the job to complete successfully.
5. Confirm that the selected version appears on TestPyPI.
6. In a clean environment with Python 3.11 or newer, install and smoke-test it:

```bash
python -m pip install --index-url https://test.pypi.org/simple/ --no-deps python-beginner-toolkit==YOUR_VERSION
python -m python_toolkit --version
python -m python_toolkit calc 12 + 8
```

Expected output includes the selected package version and `20.0` for the calculation.

## Production publication

Only after the TestPyPI upload and clean-environment installation pass:

1. Confirm the PyPI project name and Trusted Publisher settings.
2. Run the same workflow with target `pypi` and the same approved tag.
3. Approve the `pypi` environment deployment when GitHub requests approval.
4. Verify the PyPI project page and uploaded files.
5. Test installation from the production index in a clean environment:

```bash
python -m pip install python-beginner-toolkit==YOUR_VERSION
python -m python_toolkit --version
python -m python_toolkit calc 12 + 8
```

Do not rerun an upload for a version that already exists on the target index. PyPI releases are immutable; publish a new patch version for corrections.

## Later releases

Before publishing a later version, update the package version and changelog, create and verify the corresponding GitHub Release, then test the exact immutable artifacts on TestPyPI before production PyPI. Never rerun an upload for a version already present on an index.
