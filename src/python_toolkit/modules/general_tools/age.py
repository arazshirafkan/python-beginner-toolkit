"""Age estimation helpers."""

from datetime import date

from python_toolkit.core.errors import ValidationError


def estimate_age(birth_year: int, current_year: int | None = None) -> int:
    """Estimate age from birth year; month and day are not considered."""
    year = current_year if current_year is not None else date.today().year
    if year < 1 or birth_year < 1 or birth_year > year:
        raise ValidationError(f"Birth year must be between 1 and {year}.")
    return year - birth_year
