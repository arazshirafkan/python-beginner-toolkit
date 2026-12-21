"""Common two- and three-dimensional geometry calculations."""

import math

from python_toolkit.modules.math_tools.arithmetic import _finite, _result


def _positive(value: float, name: str) -> float:
    number = _finite(value, name)
    if number < 0:
        from python_toolkit.core.errors import ValidationError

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
    return _result(math.pi * _positive(radius, "radius") ** 2)


def circle_circumference(radius: float) -> float:
    """Return the circumference of a circle."""
    return _result(2 * math.pi * _positive(radius, "radius"))


def triangle_area(base: float, height: float) -> float:
    """Return triangle area from base and perpendicular height."""
    return _result(_positive(base, "base") * _positive(height, "height") / 2)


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
    return _result(4 * math.pi * _positive(radius, "radius") ** 3 / 3)


def sphere_surface_area(radius: float) -> float:
    """Return sphere surface area."""
    return _result(4 * math.pi * _positive(radius, "radius") ** 2)


def cylinder_volume(radius: float, height: float) -> float:
    """Return cylinder volume."""
    return _result(math.pi * _positive(radius, "radius") ** 2 * _positive(height, "height"))


def cylinder_surface_area(radius: float, height: float) -> float:
    """Return total cylinder surface area, including both circular ends."""
    r, h = _positive(radius, "radius"), _positive(height, "height")
    return _result(2 * math.pi * r * (r + h))
