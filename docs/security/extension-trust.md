# Extension signatures and trust policy

Version 2 accepts extension metadata only. It does not import, load, or execute extension code.

## Signature format

The optional `crypto` extra enables Ed25519 verification:

```bash
python -m pip install "python-beginner-toolkit[crypto]"
```

A publisher signs the deterministic UTF-8 JSON payload returned by
`ExtensionTrustPolicy.signing_payload(manifest)`. The signature is base64 encoded
and distributed with the manifest and a stable key ID. The application verifies
it against a locally provisioned raw 32-byte Ed25519 public key.

Private keys must remain outside the toolkit repository and outside extension
packages. Generate and protect them using an offline or hardware-backed key
management process. Never put private keys, API tokens, or signing secrets in
Git, issue comments, or application logs.

## Trust decisions

- Only keys explicitly installed in the local trust store are accepted.
- Revoked key IDs are rejected even if the signature is otherwise valid.
- Unknown keys and malformed/tampered signatures are rejected.
- API compatibility is checked after cryptographic verification.
- Signature verification authenticates metadata provenance; it does not prove
  that extension behavior is safe.
- No extension code is executed by this feature.

Key rotation requires distributing a new public key through a separately trusted
channel, adding it to the trust store, then revoking the old key after the
transition. A compromised key must be revoked immediately. Do not silently
trust first-use keys or auto-download trust roots.

## Current limitation

This release provides verification primitives, not a marketplace, key discovery
service, unattended updater, or sandbox. A future executable extension runtime
requires a separate threat model and isolation review.
