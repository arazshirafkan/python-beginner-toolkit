"""Temperature conversion tests."""

import math

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.conversion.temperature import celsius_to_fahrenheit


@pytest.mark.parametrize(
    ("celsius", "fahrenheit"),
    [
        (-40, -40),
        (0, 32),
        (100, 212),
        (37, 98.6),
        (12.5, 54.5),
    ],
)
def test_conversion(celsius: float, fahrenheit: float) -> None:
    assert celsius_to_fahrenheit(celsius) == pytest.approx(fahrenheit)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_rejects_non_finite(value: float) -> None:
    with pytest.raises(ValidationError, match="finite"):
        celsius_to_fahrenheit(value)


def test_rejects_overflow_result() -> None:
    with pytest.raises(ValidationError, match="numeric range"):
        celsius_to_fahrenheit(1e308)
