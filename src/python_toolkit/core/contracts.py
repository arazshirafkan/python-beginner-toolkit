"""Versioned contracts for tool inputs, outputs, permissions, and results."""

from __future__ import annotations

import re
from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError

TOOL_API_VERSION = "1.0"
SUPPORTED_VALUE_TYPES = frozenset(
    {"string", "integer", "number", "boolean", "object", "array"}
)
SUPPORTED_PERMISSIONS = frozenset(
    {"read-files", "write-files", "network", "system-info", "local-scheduling"}
)


@dataclass(frozen=True, slots=True)
class ToolParameter:
    name: str
    value_type: str
    required: bool = True
    description: str = ""

    def __post_init__(self) -> None:
        if not self.name.isidentifier():
            raise ValidationError("Tool parameter names must be valid identifiers.")
        if self.value_type not in SUPPORTED_VALUE_TYPES:
            raise ValidationError("Tool parameter uses an unsupported value type.")
        if type(self.required) is not bool:
            raise ValidationError("Tool parameter required flag must be boolean.")


@dataclass(frozen=True, slots=True)
class ToolContract:
    key: str
    version: str
    api_version: str
    parameters: tuple[ToolParameter, ...]
    result_type: str
    permissions: tuple[str, ...] = ()
    destructive: bool = False

    def __post_init__(self) -> None:
        if not self.key.isidentifier():
            raise ValidationError("Tool contract key must be a valid identifier.")
        if not re.fullmatch(r"\d+\.\d+\.\d+", self.version):
            raise ValidationError("Tool contract version must use MAJOR.MINOR.PATCH format.")
        if self.api_version != TOOL_API_VERSION:
            raise ValidationError("Tool contract requires an unsupported API version.")
        if self.result_type not in SUPPORTED_VALUE_TYPES:
            raise ValidationError("Tool contract uses an unsupported result type.")
        names = [item.name for item in self.parameters]
        if len(names) != len(set(names)):
            raise ValidationError("Tool contract parameter names must be unique.")
        if len(set(self.permissions)) != len(self.permissions):
            raise ValidationError("Tool contract permissions must be unique.")
        if not set(self.permissions).issubset(SUPPORTED_PERMISSIONS):
            raise ValidationError("Tool contract requests an unsupported permission.")
        if type(self.destructive) is not bool:
            raise ValidationError("Tool contract destructive flag must be boolean.")
        if self.destructive and "write-files" not in self.permissions:
            raise ValidationError("Destructive tools must declare the write-files permission.")


@dataclass(frozen=True, slots=True)
class ToolResult:
    success: bool
    data: object | None = None
    error_code: str | None = None
    error_message: str | None = None

    def __post_init__(self) -> None:
        if type(self.success) is not bool:
            raise ValidationError("Tool result success flag must be boolean.")
        if self.success and (self.error_code is not None or self.error_message is not None):
            raise ValidationError("Successful tool results cannot contain error details.")
        if not self.success and (
            not self.error_code or not self.error_message or self.data is not None
        ):
            raise ValidationError(
                "Failed tool results require error details and cannot contain result data."
            )


class ToolContractRegistry:
    """Explicit registry for versioned tool metadata; it never executes tools."""

    def __init__(self) -> None:
        self._contracts: dict[str, ToolContract] = {}

    def register(self, contract: ToolContract) -> None:
        if contract.key in self._contracts:
            raise ValidationError(f"Tool contract '{contract.key}' is already registered.")
        self._contracts[contract.key] = contract

    def get(self, key: str) -> ToolContract:
        try:
            return self._contracts[key]
        except KeyError as error:
            raise ValidationError(f"Unknown tool contract '{key}'.") from error

    def list_contracts(self) -> tuple[ToolContract, ...]:
        return tuple(self._contracts.values())
