# Publishing the 1.0.0 GitHub Release

The release workflow builds fresh wheel and source archives from `main`, validates their metadata, creates the requested Git tag if it does not exist, and publishes a GitHub Release with both archives attached.

## Publish v1.0.0

1. Open the repository's **Actions** tab.
2. Select **Publish Release**.
3. Choose **Run workflow** on the `main` branch.
4. Keep the tag input as `v1.0.0`.
5. Start the workflow and wait for the **Build and publish GitHub Release** job to succeed.
6. Verify that the `v1.0.0` tag exists and that the GitHub Release contains one wheel and one source archive.

The workflow is currently restricted to `v1.0.0` so it cannot accidentally publish a mismatched version. Update its validation and release notes before using it for a later version.

## PyPI

PyPI publication is deliberately separate. Before publishing there, configure a trusted publisher for this repository and workflow in the package's PyPI project settings, or use a properly scoped publishing credential stored in GitHub Actions. Do not commit credentials or paste them into workflow files. After ownership and trusted-publisher configuration are verified, add a separate PyPI publishing job and test it against TestPyPI first.
