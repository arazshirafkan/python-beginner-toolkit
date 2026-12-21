"""Percentage calculations."""

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.math_tools.arithmetic import _finite, _result


def percentage_of(value: float, percentage: float) -> float:
    """Return percentage percent of value."""
    return _result(_finite(value) * _finite(percentage, "percentage") / 100)


def percentage_change(original: float, new: float) -> float:
    """Return percentage change from original to new."""
    start = _finite(original, "original")
    end = _finite(new, "new")
    if start == 0:
        raise ValidationError("Original value cannot be zero for percentage change.")
    return _result((end - start) / abs(start) * 100)


def add_percentage(value: float, percentage: float) -> float:
    """Increase value by a percentage (negative percentages decrease it)."""
    number = _finite(value)
    rate = _finite(percentage, "percentage")
    return _result(number * (1 + rate / 100))
