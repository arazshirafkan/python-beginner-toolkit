"""Tests for metadata-only, permission-gated extension registration."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.core.extensions import ExtensionManifest, ExtensionRegistry


def test_extension_requires_explicit_enablement_and_permission_grants() -> None:
    manifest = ExtensionManifest(
        "sample-extension", "Sample Extension", "1.2.0", "1",
        ("text-processing",), ("read-files",),
    )
    registry = ExtensionRegistry()
    with pytest.raises(ValidationError, match="explicitly enabled"):
        registry.register(manifest)
    with pytest.raises(ValidationError, match="not all"):
        registry.register(manifest, enabled=True)
    registry.register(manifest, enabled=True, granted_permissions=("read-files",))
    assert registry.get("sample-extension") == manifest


def test_extension_registry_rejects_duplicate_registration() -> None:
    manifest = ExtensionManifest("sample-extension", "Sample", "1.0.0", "1")
    registry = ExtensionRegistry()
    registry.register(manifest, enabled=True)
    with pytest.raises(ValidationError, match="already registered"):
        registry.register(manifest, enabled=True)


def test_extension_manifest_rejects_unknown_permissions() -> None:
    with pytest.raises(ValidationError, match="unknown permission"):
        ExtensionManifest("sample-extension", "Sample", "1.0.0", "1", permissions=("shell",))


def test_extension_manifest_rejects_unsupported_api_version() -> None:
    with pytest.raises(ValidationError, match="unsupported"):
        ExtensionManifest("sample-extension", "Sample", "1.0.0", "99")


def test_extension_registry_is_metadata_only() -> None:
    manifest = ExtensionManifest("sample-extension", "Sample", "1.0.0", "1")
    registry = ExtensionRegistry()
    registry.register(manifest, enabled=True)
    assert registry.list_extensions() == (manifest,)
    assert not hasattr(manifest, "entry_point")
