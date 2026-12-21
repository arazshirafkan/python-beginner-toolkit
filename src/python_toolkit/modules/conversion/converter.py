"""Validated, offline unit conversion operations."""

import math

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.conversion.units import CATEGORIES, UNIT_DEFINITIONS, UnitDefinition


_EXACT_UNITS: dict[str, UnitDefinition] = {}
_FOLDED_UNITS: dict[str, UnitDefinition] = {}
for _unit in UNIT_DEFINITIONS:
    for _alias in (_unit.symbol, *_unit.aliases):
        _EXACT_UNITS[_alias] = _unit
        if _unit.category != "digital_storage":
            _FOLDED_UNITS[_alias.casefold()] = _unit


def _finite_number(value: float) -> float:
    """Return a finite float, translating conversion overflow to a domain error."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError("The value must be a real number.")
    try:
        result = float(value)
    except OverflowError as error:
        raise ValidationError("The value is outside the supported numeric range.") from error
    if not math.isfinite(result):
        raise ValidationError("The value must be finite.")
    return result


def resolve_unit(unit: str) -> UnitDefinition:
    """Resolve a symbol or documented alias to its canonical unit definition."""
    if not isinstance(unit, str) or not unit.strip():
        raise ValidationError("A source and target unit are required.")
    key = unit.strip()
    definition = _EXACT_UNITS.get(key)
    if definition is None:
        definition = _FOLDED_UNITS.get(key.casefold())
    if definition is None:
        raise ValidationError(f"Unknown unit: '{unit}'. Use the 'units' command to list units.")
    return definition


def convert_units(value: float, source_unit: str, target_unit: str) -> float:
    """Convert between compatible units without requiring network access."""
    number = _finite_number(value)
    source = resolve_unit(source_unit)
    target = resolve_unit(target_unit)
    if source.category != target.category:
        raise ValidationError(
            f"Incompatible units: '{source.symbol}' is {source.category}, "
            f"but '{target.symbol}' is {target.category}."
        )
    try:
        base_value = number * source.factor + source.offset
        result = (base_value - target.offset) / target.factor
    except (OverflowError, ZeroDivisionError) as error:
        raise ValidationError("The conversion is outside the supported numeric range.") from error
    if not math.isfinite(base_value) or not math.isfinite(result):
        raise ValidationError("The conversion result is outside the supported numeric range.")
    return result


def list_units(category: str | None = None) -> tuple[UnitDefinition, ...]:
    """List supported units, optionally filtered by category."""
    if category is None:
        return UNIT_DEFINITIONS
    if not isinstance(category, str) or not category.strip():
        raise ValidationError("A valid unit category is required.")
    normalized = category.strip().casefold()
    if normalized not in CATEGORIES:
        supported = ", ".join(CATEGORIES)
        raise ValidationError(f"Unknown unit category '{category}'. Supported: {supported}.")
    return tuple(unit for unit in UNIT_DEFINITIONS if unit.category == normalized)


def list_categories() -> tuple[str, ...]:
    """Return supported conversion categories in display order."""
    return CATEGORIES
