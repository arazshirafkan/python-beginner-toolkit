"""Explicit in-process registry for discoverable toolkit commands."""

import re
from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError


@dataclass(frozen=True, slots=True)
class ToolDefinition:
    """Public metadata describing one available tool."""

    key: str
    name: str
    description: str
    version: str = "1.0.0"
    category: str = "general"
    capabilities: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    requires_confirmation: bool = False

    def __post_init__(self) -> None:
        if not self.key or not self.key.isidentifier():
            raise ValidationError("Tool keys must be non-empty Python identifiers.")
        if not self.name.strip() or not self.description.strip():
            raise ValidationError("Tool names and descriptions cannot be empty.")
        if not re.fullmatch(r"\d+\.\d+\.\d+", self.version):
            raise ValidationError("Tool version must use MAJOR.MINOR.PATCH format.")
        if not re.fullmatch(r"[a-z][a-z0-9-]*", self.category):
            raise ValidationError("Tool category must be a lowercase identifier.")
        if any(not item or not re.fullmatch(r"[a-z][a-z0-9-]*", item)
               for item in self.capabilities + self.permissions):
            raise ValidationError("Capabilities and permissions must be lowercase identifiers.")
        if len(set(self.capabilities)) != len(self.capabilities):
            raise ValidationError("Tool capabilities must be unique.")
        if len(set(self.permissions)) != len(self.permissions):
            raise ValidationError("Tool permissions must be unique.")
        if type(self.requires_confirmation) is not bool:
            raise ValidationError("requires_confirmation must be a boolean.")


class ToolRegistry:
    """Small explicit registry; it does not dynamically import plugins."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        """Register a tool, rejecting duplicate keys."""
        if tool.key in self._tools:
            raise ValidationError(f"A tool with key '{tool.key}' is already registered.")
        self._tools[tool.key] = tool

    def get(self, key: str) -> ToolDefinition:
        """Return a registered tool or raise a domain validation error."""
        try:
            return self._tools[key]
        except KeyError as error:
            raise ValidationError(f"No tool is registered with key '{key}'.") from error

    def list_tools(self) -> tuple[ToolDefinition, ...]:
        """Return registered tools in their explicit registration order."""
        return tuple(self._tools.values())


def create_default_registry() -> ToolRegistry:
    """Build the application's built-in tool catalogue."""
    registry = ToolRegistry()
    registry.register(ToolDefinition("calc", "Calculator", "Perform basic arithmetic."))
    registry.register(
        ToolDefinition("temperature", "Celsius to Fahrenheit", "Convert a temperature.")
    )
    registry.register(ToolDefinition("age", "Age estimate", "Estimate age from a birth year."))
    registry.register(ToolDefinition("random", "Random number", "Generate an integer in a range."))
    registry.register(
        ToolDefinition(
            "learn",
            "Python Learning Lab",
            "Structured lessons, practice exercises, and safe answer assessment.",
        )
    )
    registry.register(
        ToolDefinition(
            "system",
            "System diagnostics",
            "Read-only OS, CPU, memory, disk, and network information.",
        )
    )
    registry.register(
        ToolDefinition(
            "math",
            "Math Toolkit",
            "Powers, percentages, ratios, statistics, and geometry.",
        )
    )
    registry.register(
        ToolDefinition(
            "dev",
            "Developer Toolkit",
            "Inspect Python source, project structure, virtual environments, and data formats.",
            category="developer",
            capabilities=("read-files",),
            permissions=("read-files",),
        )
    )
    registry.register(
        ToolDefinition(
            "automation",
            "Automation Toolkit",
            "Profile CSV data, preview file changes, and create verified backups.",
            category="automation",
            capabilities=("read-files", "write-files"),
            permissions=("read-files", "write-files"),
            requires_confirmation=True,
        )
    )
    return registry
