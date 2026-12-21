"""Unit tests for the offline conversion toolkit."""

import math

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.conversion import (
    convert_units,
    list_categories,
    list_units,
    resolve_unit,
)


@pytest.mark.parametrize(
    ("value", "source", "target", "expected"),
    [
        (1, "km", "m", 1000),
        (1, "mi", "km", 1.609344),
        (100, "cm", "m", 1),
        (1, "kg", "g", 1000),
        (1, "lb", "kg", 0.45359237),
        (1, "l", "ml", 1000),
        (1, "m3", "l", 1000),
        (1, "ha", "m2", 10000),
        (36, "km/h", "m/s", 10),
        (1, "h", "s", 3600),
        (1, "bar", "pa", 100000),
        (1, "kwh", "j", 3600000),
        (1, "B", "bit", 8),
        (1, "KiB", "B", 1024),
        (0, "C", "F", 32),
        (32, "F", "C", 0),
        (0, "C", "K", 273.15),
    ],
)
def test_unit_conversions(
    value: float, source: str, target: str, expected: float
) -> None:
    assert convert_units(value, source, target) == pytest.approx(expected)


def test_digital_storage_symbols_are_case_sensitive() -> None:
    assert convert_units(1, "B", "bit") == 8
    assert convert_units(1, "b", "byte") == pytest.approx(0.125)
    assert convert_units(1, "MB", "MiB") == pytest.approx(0.95367431640625)


def test_unit_aliases_are_supported() -> None:
    assert resolve_unit("meters").symbol == "m"
    assert resolve_unit("°C").symbol == "C"
    assert resolve_unit("kilometers").symbol == "km"


def test_incompatible_categories_are_rejected() -> None:
    with pytest.raises(ValidationError, match="Incompatible"):
        convert_units(1, "km", "kg")


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, True])
def test_non_finite_or_boolean_values_are_rejected(value: float) -> None:
    with pytest.raises(ValidationError):
        convert_units(value, "m", "km")


def test_unknown_units_are_rejected() -> None:
    with pytest.raises(ValidationError, match="Unknown unit"):
        convert_units(1, "furlong", "m")


def test_unknown_categories_are_rejected() -> None:
    with pytest.raises(ValidationError, match="Unknown unit category"):
        list_units("unknown")


def test_list_units_returns_catalogue_and_category_subset() -> None:
    assert len(list_units()) == 63
    assert len(list_units("length")) == 8
    assert "temperature" in list_categories()


def test_large_values_that_overflow_are_rejected() -> None:
    with pytest.raises(ValidationError):
        convert_units(10**1000, "m", "km")
