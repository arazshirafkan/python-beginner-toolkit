"""Common two- and three-dimensional geometry calculations."""

import math

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.math_tools.arithmetic import _finite, _result


def _positive(value: float, name: str) -> float:
    number = _finite(value, name)
    if number < 0:
        raise ValidationError(f"{name} must be non-negative.")
    return number


def square_area(side: float) -> float:
    """Return the area of a square."""
    length = _positive(side, "side")
    return _result(length * length)


def square_perimeter(side: float) -> float:
    """Return the perimeter of a square."""
    return _result(4 * _positive(side, "side"))


def rectangle_area(length: float, width: float) -> float:
    """Return the area of a rectangle."""
    return _result(_positive(length, "length") * _positive(width, "width"))


def rectangle_perimeter(length: float, width: float) -> float:
    """Return the perimeter of a rectangle."""
    return _result(2 * (_positive(length, "length") + _positive(width, "width")))


def circle_area(radius: float) -> float:
    """Return the area of a circle."""
    value = _positive(radius, "radius")
    return _result(math.pi * value * value)


def circle_circumference(radius: float) -> float:
    """Return the circumference of a circle."""
    return _result(2 * math.pi * _positive(radius, "radius"))


def triangle_area(base: float, height: float) -> float:
    """Return triangle area from base and perpendicular height."""
    return _result(_positive(base, "base") * _positive(height, "height") / 2)


def triangle_perimeter(first_side: float, second_side: float, third_side: float) -> float:
    """Return triangle perimeter after validating the triangle inequality."""
    first = _positive(first_side, "first side")
    second = _positive(second_side, "second side")
    third = _positive(third_side, "third side")
    if first + second <= third or first + third <= second or second + third <= first:
        raise ValidationError("Triangle sides must satisfy the strict triangle inequality.")
    return _result(first + second + third)


def cuboid_volume(length: float, width: float, height: float) -> float:
    """Return cuboid volume."""
    return _result(
        _positive(length, "length") * _positive(width, "width") * _positive(height, "height")
    )


def cuboid_surface_area(length: float, width: float, height: float) -> float:
    """Return total cuboid surface area."""
    a, b, c = (
        _positive(length, "length"),
        _positive(width, "width"),
        _positive(height, "height"),
    )
    return _result(2 * (a * b + a * c + b * c))


def sphere_volume(radius: float) -> float:
    """Return sphere volume."""
    value = _positive(radius, "radius")
    return _result(4 * math.pi * value * value * value / 3)


def sphere_surface_area(radius: float) -> float:
    """Return sphere surface area."""
    value = _positive(radius, "radius")
    return _result(4 * math.pi * value * value)


def cylinder_volume(radius: float, height: float) -> float:
    """Return cylinder volume."""
    r, h = _positive(radius, "radius"), _positive(height, "height")
    return _result(math.pi * r * r * h)


def cylinder_surface_area(radius: float, height: float) -> float:
    """Return total cylinder surface area, including both circular ends."""
    r, h = _positive(radius, "radius"), _positive(height, "height")
    return _result(2 * math.pi * r * (r + h))
