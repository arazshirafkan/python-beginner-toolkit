"""Descriptive statistics for finite numeric data."""

import math
from collections import Counter
from collections.abc import Iterable

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.math_tools.arithmetic import _finite, _result


def _values(data: Iterable[float]) -> list[float]:
    try:
        values = [_finite(value, "data value") for value in data]
    except TypeError as error:
        raise ValidationError("Data must be an iterable of numbers.") from error
    if not values:
        raise ValidationError("At least one data value is required.")
    return values


def _sum(values: list[float]) -> float:
    try:
        return math.fsum(values)
    except (OverflowError, ValueError) as error:
        raise ValidationError("The calculation is outside the supported numeric range.") from error


def mean(data: Iterable[float]) -> float:
    """Return the arithmetic mean."""
    values = _values(data)
    return _result(_sum(values) / len(values))


def median(data: Iterable[float]) -> float:
    """Return the middle value, or mean of the two middle values."""
    values = sorted(_values(data))
    middle = len(values) // 2
    if len(values) % 2:
        return values[middle]
    return _result(_sum([values[middle - 1], values[middle]]) / 2)


def modes(data: Iterable[float]) -> tuple[float, ...]:
    """Return every value tied for the highest frequency, in sorted order."""
    values = _values(data)
    counts = Counter(values)
    highest = max(counts.values())
    return tuple(sorted(value for value, count in counts.items() if count == highest))


def variance(data: Iterable[float], *, sample: bool = False) -> float:
    """Return population variance by default, or sample variance when requested."""
    values = _values(data)
    if sample and len(values) < 2:
        raise ValidationError("Sample variance requires at least two data values.")
    average = _sum(values) / len(values)
    divisor = len(values) - 1 if sample else len(values)
    squared_differences: list[float] = []
    for value in values:
        try:
            squared_differences.append((value - average) ** 2)
        except OverflowError as error:
            raise ValidationError(
                "The calculation is outside the supported numeric range."
            ) from error
    return _result(_sum(squared_differences) / divisor)


def standard_deviation(data: Iterable[float], *, sample: bool = False) -> float:
    """Return the population or sample standard deviation."""
    return _result(math.sqrt(variance(data, sample=sample)))
