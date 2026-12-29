"""Tests for versioned API compatibility semantics."""
from python_toolkit.core.contracts import is_api_version_compatible


def test_api_compatibility_accepts_older_minor_with_same_major():
    assert is_api_version_compatible("1.0", "1.3")
    assert is_api_version_compatible("1.3", "1.3")


def test_api_compatibility_rejects_newer_minor_or_different_major():
    assert not is_api_version_compatible("1.4", "1.3")
    assert not is_api_version_compatible("2.0", "1.3")
    assert not is_api_version_compatible("1", "1.3")
