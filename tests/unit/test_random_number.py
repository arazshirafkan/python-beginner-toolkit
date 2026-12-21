"""Random integer tests."""

from unittest.mock import patch

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.general_tools.random_number import random_integer


def test_inclusive_range() -> None:
    with patch(
        "python_toolkit.modules.general_tools.random_number.random.randint",
        return_value=4,
    ) as mocked:
        assert random_integer(1, 6) == 4
    mocked.assert_called_once_with(1, 6)


def test_single_value_range() -> None:
    assert random_integer(5, 5) == 5


def test_reversed_range() -> None:
    with pytest.raises(ValidationError, match="start"):
        random_integer(10, 1)
