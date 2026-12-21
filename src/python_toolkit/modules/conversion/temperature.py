"""Backward-compatible temperature conversion functions."""

import math

from python_toolkit.core.errors import ValidationError


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit while preserving the original API result."""
    if isinstance(celsius, bool) or not isinstance(celsius, (int, float)):
        raise ValidationError("Temperature must be a real number.")
    try:
        value = float(celsius)
    except OverflowError as error:
        raise ValidationError(
            "Temperature is outside the supported numeric range."
        ) from error
    if not math.isfinite(value):
        raise ValidationError("Temperature must be a finite number.")
    result = (value * 9 / 5) + 32
    if not math.isfinite(result):
        raise ValidationError("The result is outside the supported numeric range.")
    return result
