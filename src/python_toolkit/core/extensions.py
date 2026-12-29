"""Metadata-only extension registration with explicit permission grants.

This module deliberately does not import, load, or execute third-party code.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError

SUPPORTED_EXTENSION_API = "1"
ALLOWED_CAPABILITIES = frozenset(
    {"read-files", "write-files", "network", "system-info", "local-scheduling",
     "learning-content", "text-processing"}
)
ALLOWED_PERMISSIONS = frozenset(
    {"read-files", "write-files", "network", "system-info", "local-scheduling"}
)


@dataclass(frozen=True, slots=True)
class ExtensionManifest:
    extension_id: str
    name: str
    version: str
    api_version: str
    capabilities: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,63}", self.extension_id):
            raise ValidationError("Extension ID must be a lowercase slug of 2-64 characters.")
        if not self.name.strip():
            raise ValidationError("Extension name cannot be empty.")
        if not re.fullmatch(r"\\d+\\.\\d+\\.\\d+", self.version):
            raise ValidationError("Extension version must use MAJOR.MINOR.PATCH format.")
        if self.api_version != SUPPORTED_EXTENSION_API:
            raise ValidationError("Extension requires an unsupported toolkit API version.")
        if len(set(self.capabilities)) != len(self.capabilities):
            raise ValidationError("Extension capabilities must be unique.")
        if len(set(self.permissions)) != len(self.permissions):
            raise ValidationError("Extension permissions must be unique.")
        if not set(self.capabilities).issubset(ALLOWED_CAPABILITIES):
            raise ValidationError("Extension requests an unknown capability.")
        if not set(self.permissions).issubset(ALLOWED_PERMISSIONS):
            raise ValidationError("Extension requests an unknown permission.")


class ExtensionRegistry:
    """Store explicitly enabled extension metadata; never load extension code."""

    def __init__(self) -> None:
        self._extensions: dict[str, ExtensionManifest] = {}

    def register(
        self,
        manifest: ExtensionManifest,
        *,
        enabled: bool = False,
        granted_permissions: tuple[str, ...] = (),
    ) -> None:
        if not enabled:
            raise ValidationError("Extension must be explicitly enabled by the user.")
        if manifest.extension_id in self._extensions:
            raise ValidationError(f"Extension '{manifest.extension_id}' is already registered.")
        if not set(manifest.permissions).issubset(granted_permissions):
            raise ValidationError("Extension permissions have not all been explicitly granted.")
        self._extensions[manifest.extension_id] = manifest

    def get(self, extension_id: str) -> ExtensionManifest:
        try:
            return self._extensions[extension_id]
        except KeyError as error:
            raise ValidationError(f"Unknown extension '{extension_id}'.") from error

    def list_extensions(self) -> tuple[ExtensionManifest, ...]:
        return tuple(self._extensions.values())
