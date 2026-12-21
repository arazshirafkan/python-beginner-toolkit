"""Pure calculator operations."""

import math

from python_toolkit.core.errors import ValidationError


OPERATORS = {"+", "-", "*", "/"}


def calculate(first: float, operator: str, second: float) -> float:
    """Calculate one of the four basic arithmetic operations."""
    if not math.isfinite(first) or not math.isfinite(second):
        raise ValidationError("Numbers must be finite values.")
    if operator not in OPERATORS:
        raise ValidationError("Unknown operation. Choose +, -, *, or /.")
    if operator == "/" and second == 0:
        raise ValidationError("You cannot divide by zero.")

    operations = {
        "+": lambda: first + second,
        "-": lambda: first - second,
        "*": lambda: first * second,
        "/": lambda: first / second,
    }
    result = operations[operator]()
    if not math.isfinite(result):
        raise ValidationError("The result is outside the supported numeric range.")
    return result
