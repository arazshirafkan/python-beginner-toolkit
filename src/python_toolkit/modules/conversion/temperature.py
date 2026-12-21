"""Backward-compatible temperature conversion functions."""

from python_toolkit.modules.conversion.converter import convert_units


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit using the shared unit catalogue."""
    return convert_units(celsius, "C", "F")
