"""Ratio simplification and scaling."""

import math

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.math_tools.arithmetic import _finite, _result


def simplify_ratio(first: int, second: int) -> tuple[int, int]:
    """Reduce an integer ratio to lowest terms."""
    if any(isinstance(value, bool) or not isinstance(value, int) for value in (first, second)):
        raise ValidationError("Ratio parts must be integers.")
    if first == 0 and second == 0:
        raise ValidationError("A ratio cannot have both parts equal to zero.")
    divisor = math.gcd(first, second)
    return first // divisor, second // divisor


def split_total(first: float, second: float, total: float) -> tuple[float, float]:
    """Split a non-negative total according to a non-negative ratio."""
    left = _finite(first, "first ratio part")
    right = _finite(second, "second ratio part")
    amount = _finite(total, "total")
    if left < 0 or right < 0 or amount < 0:
        raise ValidationError("Ratio parts and total must be non-negative.")
    combined = left + right
    if not math.isfinite(combined):
        raise ValidationError("The sum of ratio parts is outside the supported numeric range.")
    if combined == 0:
        raise ValidationError("Ratio parts cannot both be zero.")
    first_share = _result(amount * left / combined)
    second_share = _result(amount * right / combined)
    return first_share, second_share
