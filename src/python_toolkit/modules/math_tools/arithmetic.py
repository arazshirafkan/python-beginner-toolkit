"""Extended arithmetic operations with explicit numeric-domain validation."""

import math

from python_toolkit.core.errors import ValidationError


def _finite(value: float, name: str = "value") -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a real number.")
    try:
        result = float(value)
    except OverflowError as error:
        raise ValidationError(f"{name} is outside the supported numeric range.") from error
    if not math.isfinite(result):
        raise ValidationError(f"{name} must be finite.")
    return result


def _result(value: float) -> float:
    if not math.isfinite(value):
        raise ValidationError("The result is outside the supported numeric range.")
    return value


def power(base: float, exponent: float) -> float:
    """Raise base to exponent; reject complex and non-finite results."""
    base_value = _finite(base, "base")
    exponent_value = _finite(exponent, "exponent")
    try:
        result = base_value**exponent_value
    except (OverflowError, ZeroDivisionError, ValueError) as error:
        raise ValidationError("The requested power is outside the real numeric domain.") from error
    if isinstance(result, complex):
        raise ValidationError("The requested power would produce a complex result.")
    return _result(float(result))


def root(value: float, degree: int = 2) -> float:
    """Return a real nth root; odd roots of negative values are supported."""
    number = _finite(value)
    if isinstance(degree, bool) or not isinstance(degree, int) or degree == 0:
        raise ValidationError("Root degree must be a non-zero integer.")
    if number == 0 and degree < 0:
        raise ValidationError("Zero cannot have a negative root degree.")
    if number < 0 and degree % 2 == 0:
        raise ValidationError("An even root of a negative number is not real.")
    try:
        result = -((-number) ** (1 / degree)) if number < 0 else number ** (1 / degree)
    except (OverflowError, ZeroDivisionError) as error:
        raise ValidationError(\n            "The requested root is outside the supported numeric range."\n        ) from error
    return _result(result)
