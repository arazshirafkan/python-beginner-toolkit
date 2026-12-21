"""Temperature conversion functions."""

import math

from python_toolkit.core.errors import ValidationError


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    if not math.isfinite(celsius):
        raise ValidationError("Temperature must be a finite number.")
    result = (celsius * 9 / 5) + 32
    if not math.isfinite(result):
        raise ValidationError("The result is outside the supported numeric range.")
    return result
