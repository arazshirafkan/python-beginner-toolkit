# Math Toolkit

This document describes the formulas, numeric behavior, and CLI entry points added in Phase 2.

## Arithmetic

| Operation | Formula / behavior |
|---|---|
| Power | (a^b), when the result is real and finite |
| nth root | (sqrt[n]{a}); odd roots of negative values are supported |

Even roots of negative values, zero with a negative root degree, complex results, and non-finite results are rejected.

## Percentages

| Operation | Formula |
|---|---|
| Percentage of | (x \times p / 100) |
| Percentage change | ((new - original) / |original| \times 100) |
| Increase/decrease by a percentage | (x \times (1 + p/100)) |

Percentage change requires a non-zero original value. Negative percentages represent a decrease.

## Ratios

- Integer ratios are reduced by the greatest common divisor.
- Proportional splitting allocates a non-negative total using two non-negative ratio parts.
- A ratio with both parts equal to zero is invalid.

## Descriptive statistics

| Statistic | Definition |
|---|---|
| Mean | Sum of observations divided by count |
| Median | Middle sorted value, or mean of the two middle values |
| Mode | Every value tied for the highest frequency |
| Population variance | Sum of squared deviations divided by (N) |
| Sample variance | Sum of squared deviations divided by (N-1) |
| Standard deviation | Square root of the corresponding variance |

At least one observation is required. Sample variance and sample standard deviation require at least two observations.

## Geometry

| Shape | Measurement | Formula |
|---|---|---|
| Square | Area / perimeter | (s^2) / (4s) |
| Rectangle | Area / perimeter | (lw) / (2(l+w)) |
| Circle | Area / circumference | (pi r^2) / (2pi r) |
| Triangle | Area / perimeter | (bh/2) / (a+b+c), where (h) is perpendicular to the base |
| Cuboid | Volume / surface area | (lwh) / (2(lw+lh+wh)) |
| Sphere | Volume / surface area | (4pi r^3/3) / (4pi r^2) |
| Cylinder | Volume / total surface area | (pi r^2h) / (2pi r(r+h)) |

Dimensions must be finite and non-negative. Zero dimensions are allowed and produce zero-valued measurements.

## Precision and errors

Public operations return Python `float` values and do not round intermediate results. Python floats use IEEE 754 double precision, so some decimal fractions cannot be represented exactly. Tests use approximate comparisons where appropriate. Presentation-layer rounding is the caller's responsibility.

Invalid domains and results outside the finite floating-point range raise `ValidationError`. No third-party runtime dependency is required.

## CLI examples

```bash
python -m python_toolkit power 2 8
python -m python_toolkit root -27 --degree 3
python -m python_toolkit percent of 200 15
python -m python_toolkit percent change 80 100
python -m python_toolkit ratio simplify 150 100
python -m python_toolkit ratio split 1 3 100
python -m python_toolkit stats mean 1 2 3 4
python -m python_toolkit stats variance --sample 2 4 6 8
python -m python_toolkit geometry circle-area 5
python -m python_toolkit geometry cuboid-volume 2 3 4
```

Run `python -m python_toolkit --help` for the complete command reference.
