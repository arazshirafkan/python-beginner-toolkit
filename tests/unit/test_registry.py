"""Tool registry tests."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.core.registry import (
    ToolDefinition,
    ToolRegistry,
    create_default_registry,
)


def test_default_registry_contains_existing_tools_in_menu_order() -> None:
    keys = [tool.key for tool in create_default_registry().list_tools()]
    assert keys == [
        "calc",
        "temperature",
        "age",
        "random",
        "learn",
        "system",
        "math",
        "dev",
        "automation",
    ]


def test_register_and_get_tool() -> None:
    registry = ToolRegistry()
    tool = ToolDefinition("sample", "Sample", "A sample tool.")
    registry.register(tool)
    assert registry.get("sample") == tool


def test_registry_rejects_duplicate_keys() -> None:
    registry = ToolRegistry()
    tool = ToolDefinition("sample", "Sample", "A sample tool.")
    registry.register(tool)
    with pytest.raises(ValidationError, match="already registered"):
        registry.register(tool)


def test_registry_rejects_unknown_key() -> None:
    with pytest.raises(ValidationError, match="No tool is registered"):
        ToolRegistry().get("missing")


@pytest.mark.parametrize(
    ("key", "name", "description"),
    [("", "Sample", "Description"), ("not valid", "Sample", "Description"),
     ("sample", " ", "Description"), ("sample", "Sample", " ")],
)
def test_tool_definition_validates_metadata(
    key: str, name: str, description: str
) -> None:
    with pytest.raises(ValidationError):
        ToolDefinition(key, name, description)



def test_interactive_actions_cover_every_registered_tool() -> None:
    from python_toolkit.cli.app import _interactive_actions

    registered = {tool.key for tool in create_default_registry().list_tools()}
    assert set(_interactive_actions()) == registered
