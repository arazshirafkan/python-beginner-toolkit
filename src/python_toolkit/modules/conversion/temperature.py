"""Temperature conversion functions."""
import math
from python_toolkit.core.errors import ValidationError
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    if not math.isfinite(celsius):
        raise ValidationError("Temperature must be a finite number.")
    return (celsius * 9 / 5) + 32
