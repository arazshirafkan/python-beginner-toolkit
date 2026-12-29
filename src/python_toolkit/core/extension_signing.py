"""Ed25519 signature verification and explicit extension trust policy.

The toolkit verifies metadata only. It never imports or executes extension code.
Private signing keys are deliberately outside this package and must never be stored here.
"""
from __future__ import annotations

import base64
import binascii
import json
from dataclasses import dataclass
from collections.abc import Mapping

from python_toolkit.core.errors import ValidationError
from python_toolkit.core.extensions import ExtensionManifest, SUPPORTED_EXTENSION_API


@dataclass(frozen=True, slots=True)
class SignedExtension:
    manifest: ExtensionManifest
    key_id: str
    signature_base64: str


@dataclass(frozen=True, slots=True)
class TrustDecision:
    trusted: bool
    key_id: str
    reason: str


class ExtensionTrustPolicy:
    """Verify Ed25519 signatures against owner-approved public keys and revocations."""

    def __init__(
        self,
        trusted_public_keys: Mapping[str, bytes],
        *,
        revoked_key_ids: tuple[str, ...] = (),
        require_signature: bool = True,
    ) -> None:
        if not trusted_public_keys and require_signature:
            raise ValidationError("At least one trusted public key is required.")
        if len(set(trusted_public_keys)) != len(trusted_public_keys):
            raise ValidationError("Trusted key IDs must be unique.")
        if any(not key_id or len(key_id) > 128 for key_id in trusted_public_keys):
            raise ValidationError("Trusted key IDs must contain 1-128 characters.")
        if len(set(revoked_key_ids)) != len(revoked_key_ids):
            raise ValidationError("Revoked key IDs must be unique.")
        self._keys = dict(trusted_public_keys)
        self._revoked = frozenset(revoked_key_ids)
        self.require_signature = require_signature

    @staticmethod
    def signing_payload(manifest: ExtensionManifest) -> bytes:
        """Return the deterministic UTF-8 bytes that extension publishers sign."""
        payload = {
            "extension_id": manifest.extension_id,
            "name": manifest.name,
            "version": manifest.version,
            "api_version": manifest.api_version,
            "capabilities": sorted(manifest.capabilities),
            "permissions": sorted(manifest.permissions),
        }
        return json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")

    def verify(self, signed: SignedExtension) -> TrustDecision:
        if not self.require_signature and not signed.signature_base64:
            return TrustDecision(
                False, signed.key_id,
                "Unsigned extensions are not verified; metadata-only preview only.",
            )
        if signed.key_id in self._revoked:
            return TrustDecision(False, signed.key_id, "Signing key has been revoked.")
        public_key = self._keys.get(signed.key_id)
        if public_key is None:
            return TrustDecision(
                False, signed.key_id, "Signing key is not in the local trust store."
            )
        try:
            signature = base64.b64decode(signed.signature_base64, validate=True)
        except (ValueError, binascii.Error):
            return TrustDecision(False, signed.key_id, "Signature is not valid base64.")
        try:
            from cryptography.exceptions import InvalidSignature
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        except ImportError as error:
            raise ValidationError(
                "Ed25519 verification requires the optional 'crypto' extra."
            ) from error
        try:
            key = Ed25519PublicKey.from_public_bytes(public_key)
            key.verify(signature, self.signing_payload(signed.manifest))
        except (ValueError, InvalidSignature):
            return TrustDecision(False, signed.key_id, "Ed25519 signature verification failed.")
        if signed.manifest.api_version != SUPPORTED_EXTENSION_API:
            return TrustDecision(False, signed.key_id, "Extension API version is incompatible.")
        return TrustDecision(True, signed.key_id, "Signature verified and key is trusted.")
