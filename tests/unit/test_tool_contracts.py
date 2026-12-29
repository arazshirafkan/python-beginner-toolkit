"""Tests for versioned tool schemas and standardized results."""

import pytest

from python_toolkit.core.contracts import (
    TOOL_API_VERSION,
    ToolContract,
    ToolContractRegistry,
    ToolParameter,
    ToolResult,
)
from python_toolkit.core.errors import ValidationError


def test_tool_contract_registers_versioned_input_and_output_schema() -> None:
    contract = ToolContract(
        "rename_file",
        "1.0.0",
        TOOL_API_VERSION,
        (
            ToolParameter("source", "string"),
            ToolParameter("destination", "string"),
            ToolParameter("overwrite", "boolean", required=False),
        ),
        "object",
        ("read-files", "write-files"),
        destructive=True,
    )
    registry = ToolContractRegistry()
    registry.register(contract)
    assert registry.get("rename_file") == contract
    assert len(registry.list_contracts()) == 1


def test_destructive_contract_requires_write_permission() -> None:
    with pytest.raises(ValidationError, match="write-files"):
        ToolContract("delete_file", "1.0.0", "1.0", (), "boolean", destructive=True)


def test_contract_rejects_duplicate_parameters_and_unknown_permissions() -> None:
    with pytest.raises(ValidationError, match="unique"):
        ToolContract(
            "sample", "1.0.0", "1.0",
            (ToolParameter("path", "string"), ToolParameter("path", "string")),
            "object",
        )
    with pytest.raises(ValidationError, match="unsupported permission"):
        ToolContract("sample", "1.0.0", "1.0", (), "object", ("shell",))


def test_tool_result_success_and_failure_shapes_are_consistent() -> None:
    assert ToolResult(True, data={"value": 1}).success
    with pytest.raises(ValidationError, match="error details"):
        ToolResult(False, data={"value": 1})
    with pytest.raises(ValidationError, match="cannot contain error details"):
        ToolResult(True, data=1, error_code="bad", error_message="bad")


def test_contract_registry_rejects_duplicate_keys() -> None:
    contract = ToolContract("sample", "1.0.0", "1.0", (), "object")
    registry = ToolContractRegistry()
    registry.register(contract)
    with pytest.raises(ValidationError, match="already registered"):
        registry.register(contract)



def test_tool_deprecation_notice_tracks_warning_and_removal_versions() -> None:
    contract = ToolContract(
        "legacy_reader",
        "1.2.0",
        TOOL_API_VERSION,
        (),
        "object",
        deprecated_since="2.1.0",
        removal_in="3.0.0",
        replacement="modern_reader",
    )
    assert contract.deprecation_notice("2.0.9") is None
    warning = contract.deprecation_notice("2.1.0")
    assert warning is not None
    assert warning.replacement == "modern_reader"
    assert warning.removal_due is False
    removal = contract.deprecation_notice("3.0.0")
    assert removal is not None and removal.removal_due is True


def test_tool_deprecation_metadata_rejects_incomplete_or_invalid_lifecycle() -> None:
    with pytest.raises(ValidationError, match="requires both"):
        ToolContract(
            "legacy_reader", "1.0.0", TOOL_API_VERSION, (), "object",
            deprecated_since="2.0.0",
        )
    with pytest.raises(ValidationError, match="later"):
        ToolContract(
            "legacy_reader", "1.0.0", TOOL_API_VERSION, (), "object",
            deprecated_since="2.0.0", removal_in="2.0.0",
        )
    contract = ToolContract("stable", "1.0.0", TOOL_API_VERSION, (), "object")
    with pytest.raises(ValidationError, match="MAJOR.MINOR.PATCH"):
        contract.deprecation_notice("2.0")
