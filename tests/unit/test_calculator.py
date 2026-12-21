"""Calculator tests."""

import math

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.math_tools.calculator import calculate


@pytest.mark.parametrize(
    ("a", "op", "b", "expected"),
    [
        (2, "+", 3, 5),
        (7, "-", 4, 3),
        (3, "*", 4, 12),
        (8, "/", 2, 4),
        (-2, "+", 1, -1),
        (0.1, "+", 0.2, pytest.approx(0.3)),
    ],
)
def test_calculate_operations(a: float, op: str, b: float, expected: float) -> None:
    assert calculate(a, op, b) == expected


def test_division_by_zero() -> None:
    with pytest.raises(ValidationError, match="zero"):
        calculate(5, "/", 0)


def test_unknown_operator() -> None:
    with pytest.raises(ValidationError, match="Unknown"):
        calculate(5, "%", 2)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_rejects_non_finite_operands(value: float) -> None:
    with pytest.raises(ValidationError, match="finite"):
        calculate(value, "+", 1)


def test_rejects_overflow_result() -> None:
    with pytest.raises(ValidationError, match="numeric range"):
        calculate(1e308, "*", 1e308)
