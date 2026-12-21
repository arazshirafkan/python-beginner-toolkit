"""Mathematical operations exposed by the toolkit."""

from python_toolkit.modules.math_tools.arithmetic import power, root
from python_toolkit.modules.math_tools.calculator import calculate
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

__all__ = [
    "add_percentage",
    "calculate",
    "circle_area",
    "circle_circumference",
    "cuboid_surface_area",
    "cuboid_volume",
    "cylinder_surface_area",
    "cylinder_volume",
    "mean",
    "median",
    "modes",
    "percentage_change",
    "percentage_of",
    "power",
    "rectangle_area",
    "rectangle_perimeter",
    "root",
    "simplify_ratio",
    "split_total",
    "sphere_surface_area",
    "sphere_volume",
    "square_area",
    "square_perimeter",
    "standard_deviation",
    "triangle_area",
    "triangle_perimeter",
    "variance",
]
