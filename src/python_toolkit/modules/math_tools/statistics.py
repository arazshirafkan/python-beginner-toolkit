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


def mean(data: Iterable[float]) -> float:
    """Return the arithmetic mean."""
    values = _values(data)
    return _result(math.fsum(values) / len(values))


def median(data: Iterable[float]) -> float:
    """Return the middle value, or mean of the two middle values."""
    values = sorted(_values(data))
    middle = len(values) // 2
    if len(values) % 2:
        return values[middle]
    return _result(math.fsum((values[middle - 1], values[middle])) / 2)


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
    average = math.fsum(values) / len(values)
    divisor = len(values) - 1 if sample else len(values)
    return _result(math.fsum((value - average) ** 2 for value in values) / divisor)


def standard_deviation(data: Iterable[float], *, sample: bool = False) -> float:
    """Return the population or sample standard deviation."""
    return _result(math.sqrt(variance(data, sample=sample)))
