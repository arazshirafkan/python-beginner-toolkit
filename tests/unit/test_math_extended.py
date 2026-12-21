"""Tests for the extended Math Toolkit."""

import math

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.math_tools.arithmetic import power, root
from python_toolkit.modules.math_tools.geometry import (
    circle_area,
    circle_circumference,
    cuboid_surface_area,
    cuboid_volume,
    cylinder_surface_area,
    cylinder_volume,
    rectangle_area,
    rectangle_perimeter,
    sphere_surface_area,
    sphere_volume,
    square_area,
    square_perimeter,
    triangle_area,
    triangle_perimeter,
)
from python_toolkit.modules.math_tools.percentages import (
    add_percentage,
    percentage_change,
    percentage_of,
)
from python_toolkit.modules.math_tools.ratios import simplify_ratio, split_total
from python_toolkit.modules.math_tools.statistics import (
    mean,
    median,
    modes,
    standard_deviation,
    variance,
)


@pytest.mark.parametrize(
    ("base", "exponent", "expected"),
    [(2, 3, 8), (9, 0.5, 3), (2, -2, 0.25), (0, 0, 1)],
)
def test_power(base: float, exponent: float, expected: float) -> None:
    assert power(base, exponent) == pytest.approx(expected)


def test_power_rejects_complex_and_zero_negative_exponent() -> None:
    with pytest.raises(ValidationError):
        power(-2, 0.5)
    with pytest.raises(ValidationError):
        power(0, -1)


@pytest.mark.parametrize(
    ("value", "degree", "expected"),
    [(27, 3, 3), (-27, 3, -3), (16, 2, 4), (0, 4, 0)],
)
def test_root(value: float, degree: int, expected: float) -> None:
    assert root(value, degree) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("value", "degree"),
    [(-4, 2), (4, 0), (4, 1.5)],
)
def test_root_rejects_invalid_domain(value: float, degree: int) -> None:
    with pytest.raises(ValidationError):
        root(value, degree)  # type: ignore[arg-type]


def test_root_rejects_zero_with_negative_degree() -> None:
    with pytest.raises(ValidationError):
        root(0, -2)


def test_percentages() -> None:
    assert percentage_of(200, 15) == 30
    assert percentage_change(80, 100) == 25
    assert percentage_change(100, 80) == -20
    assert add_percentage(100, 12.5) == 112.5
    assert add_percentage(100, -10) == 90


def test_percentage_change_rejects_zero_original() -> None:
    with pytest.raises(ValidationError, match="zero"):
        percentage_change(0, 10)


def test_math_rejects_huge_integer_conversion() -> None:
    with pytest.raises(ValidationError):
        power(10**10000, 1)


def test_ratios() -> None:
    assert simplify_ratio(150, 100) == (3, 2)
    assert simplify_ratio(-6, 9) == (-2, 3)
    assert split_total(1, 3, 100) == (25, 75)


@pytest.mark.parametrize(
    ("first", "second"),
    [(0, 0), (1.5, 2), (True, 2)],
)
def test_ratio_validation(first: int, second: int) -> None:
    with pytest.raises(ValidationError):
        simplify_ratio(first, second)  # type: ignore[arg-type]


def test_split_total_rejects_invalid_ratio() -> None:
    with pytest.raises(ValidationError):
        split_total(0, 0, 10)
    with pytest.raises(ValidationError):
        split_total(-1, 2, 10)


def test_statistics() -> None:
    assert mean([1, 2, 3, 4]) == 2.5
    assert median([1, 3, 2]) == 2
    assert median([1, 2, 3, 4]) == 2.5
    assert modes([1, 1, 2, 2, 3]) == (1, 2)
    assert variance([1, 2, 3]) == pytest.approx(2 / 3)
    assert variance([1, 2, 3], sample=True) == 1
    assert standard_deviation([1, 2, 3]) == pytest.approx(math.sqrt(2 / 3))


@pytest.mark.parametrize("data", [[], [math.nan], [math.inf]])
def test_statistics_reject_empty_or_non_finite_data(data: list[float]) -> None:
    with pytest.raises(ValidationError):
        mean(data)


def test_sample_statistics_require_two_values() -> None:
    with pytest.raises(ValidationError):
        variance([5], sample=True)


def test_geometry_2d() -> None:
    assert square_area(4) == 16
    assert square_perimeter(4) == 16
    assert rectangle_area(4, 5) == 20
    assert rectangle_perimeter(4, 5) == 18
    assert circle_area(1) == pytest.approx(math.pi)
    assert circle_circumference(1) == pytest.approx(2 * math.pi)
    assert triangle_area(4, 3) == 6
    assert triangle_perimeter(3, 4, 5) == 12


def test_geometry_3d() -> None:
    assert cuboid_volume(2, 3, 4) == 24
    assert cuboid_surface_area(2, 3, 4) == 52
    assert sphere_volume(1) == pytest.approx(4 * math.pi / 3)
    assert sphere_surface_area(1) == pytest.approx(4 * math.pi)
    assert cylinder_volume(1, 2) == pytest.approx(2 * math.pi)
    assert cylinder_surface_area(1, 2) == pytest.approx(6 * math.pi)


def test_geometry_rejects_negative_dimensions() -> None:
    with pytest.raises(ValidationError):
        square_area(-1)
    with pytest.raises(ValidationError):
        cuboid_volume(1, -2, 3)
    with pytest.raises(ValidationError):
        triangle_perimeter(1, 2, 3)


def test_geometry_rejects_overflowing_measurement() -> None:
    with pytest.raises(ValidationError):
        sphere_volume(1e308)


def test_ratio_split_rejects_overflowing_result() -> None:
    with pytest.raises(ValidationError):
        split_total(1e308, 1, 1e308)
