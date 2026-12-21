# Security Policy

## Supported versions

Security fixes are applied to the latest code on the `main` branch. Older releases may not receive security updates; upgrade to the latest supported release before reporting an issue.

## Reporting a vulnerability

Please do not publish exploitable details in a public issue or pull request.

Use GitHub's private vulnerability reporting / Security Advisories feature for this repository when it is available. Include the affected commit or version, Python and operating-system versions, a concise impact description, and safe reproduction steps. Do not include real credentials, private learning databases, or personal data.

If private reporting is unavailable, contact the repository maintainer through a private GitHub communication channel and request a secure reporting route before sharing technical details.

We aim to acknowledge reports within seven days and will coordinate validation, remediation, and disclosure with the reporter. These are response goals, not a guarantee of a fixed resolution date.

## Security scope and design

- The toolkit is a local, offline CLI application. It does not provide a network service or authenticate remote users.
- Runtime features use the Python standard library; development and audit tools are not runtime dependencies.
- File operations are preview-first, require explicit confirmation, reject symbolic-link targets, and do not provide deletion.
- File scans do not follow symbolic links. Duplicate detection streams file contents through SHA-256.
- Text, CSV, JSON, and learning-backup inputs have documented size and count limits.
- Learning backup imports validate their schema and content before transactional database writes.
- Arbitrary submitted Python code is never evaluated or executed by the Learning Lab.

## Known limitations

Filesystem operations are designed for ordinary local use, not as a security boundary against a hostile process that can concurrently replace directory entries or modify files while an operation is in progress. Do not run file mutations in directories writable by untrusted users.

The application stores learning progress locally without encryption. Protect the operating-system account and its home directory using normal OS access controls. Backups may contain learning activity and preferences; store and share them accordingly.

The toolkit does not guarantee secure deletion of files, database pages, filesystem snapshots, or backup copies.
