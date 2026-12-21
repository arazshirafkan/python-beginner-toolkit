"""Explicit in-process registry for discoverable toolkit commands."""

from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError


@dataclass(frozen=True, slots=True)
class ToolDefinition:
    """Public metadata describing one available tool."""

    key: str
    name: str
    description: str

    def __post_init__(self) -> None:
        if not self.key or not self.key.isidentifier():
            raise ValidationError("Tool keys must be non-empty Python identifiers.")
        if not self.name.strip() or not self.description.strip():
            raise ValidationError("Tool names and descriptions cannot be empty.")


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
    return registry
