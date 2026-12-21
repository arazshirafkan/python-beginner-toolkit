"""Random integer generation."""

import random

from python_toolkit.core.errors import ValidationError


def random_integer(start: int, end: int) -> int:
    """Return a random integer in the inclusive range [start, end]."""
    if start > end:
        raise ValidationError("The start of the range cannot be greater than the end.")
    return random.randint(start, end)
