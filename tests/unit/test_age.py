"""Age estimation tests."""

from datetime import date

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.general_tools.age import estimate_age


def test_explicit_current_year() -> None:
    assert estimate_age(2000, 2026) == 26


def test_uses_current_year() -> None:
    assert estimate_age(2000) == date.today().year - 2000


@pytest.mark.parametrize(
    ("birth", "current"),
    [(0, 2026), (2027, 2026), (-1, 2026), (2000, 0)],
)
def test_rejects_invalid_years(birth: int, current: int) -> None:
    with pytest.raises(ValidationError):
        estimate_age(birth, current)
