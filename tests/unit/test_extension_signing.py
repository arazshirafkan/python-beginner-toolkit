"""Tests for Ed25519 extension provenance and trust decisions."""
import base64

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.core.extensions import ExtensionManifest
from python_toolkit.core.extension_signing import ExtensionTrustPolicy, SignedExtension


def make_signed():
    pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    manifest = ExtensionManifest("signed-extension", "Signed", "1.0.0", "1")
    policy = ExtensionTrustPolicy({"publisher-1": public})
    signature = base64.b64encode(private.sign(policy.signing_payload(manifest))).decode("ascii")
    return policy, SignedExtension(manifest, "publisher-1", signature)


def test_valid_signature_is_trusted():
    policy, signed = make_signed()
    result = policy.verify(signed)
    assert result.trusted and result.key_id == "publisher-1"


def test_tampered_manifest_is_rejected():
    policy, signed = make_signed()
    changed = ExtensionManifest("signed-extension", "Tampered", "1.0.0", "1")
    result = policy.verify(SignedExtension(changed, signed.key_id, signed.signature_base64))
    assert not result.trusted and "failed" in result.reason


def test_revoked_and_unknown_keys_are_rejected():
    policy, signed = make_signed()
    public_key = policy._keys["publisher-1"]
    revoked = ExtensionTrustPolicy(
        {"publisher-1": public_key}, revoked_key_ids=("publisher-1",)
    )
    assert "revoked" in revoked.verify(signed).reason
    unknown = ExtensionTrustPolicy({"other": public_key}).verify(signed)
    assert "not in" in unknown.reason


def test_trust_store_requires_keys_when_signatures_are_mandatory():
    with pytest.raises(ValidationError, match="public key"):
        ExtensionTrustPolicy({})
