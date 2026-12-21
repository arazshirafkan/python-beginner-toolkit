"""Tests for bounded CSV inspection and transformations."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.text_tools.csv_tools import inspect_csv, select_csv_columns


def test_inspect_csv_reports_shape() -> None:
    result = inspect_csv("name,city\nAli,Tehran\nKimia,London\n")
    assert result.headers == ("name", "city")
    assert result.row_count == 2
    assert result.column_count == 2


def test_select_csv_columns_reorders_and_quotes_values() -> None:
    source = 'name,note,city\nAli,"hello, world",Tehran\n'
    result = select_csv_columns(source, ["city", "note"])
    assert result == 'city,note\nTehran,"hello, world"\n'


def test_csv_custom_delimiter() -> None:
    result = inspect_csv("name;age\nAli;22", delimiter=";")
    assert result.column_count == 2
    assert result.row_count == 1


@pytest.mark.parametrize(
    "source",
    [
        "name,name\nAli,22",
        "name,age\nAli",
        "name,age\nAli,22,extra",
        ",age\nAli,22",
        'name,age\nAli,"unterminated',
    ],
)
def test_malformed_csv_is_rejected(source: str) -> None:
    with pytest.raises(ValidationError):
        inspect_csv(source)


def test_select_csv_rejects_missing_or_duplicate_columns() -> None:
    with pytest.raises(ValidationError, match="Unknown CSV"):
        select_csv_columns("a,b\n1,2", ["c"])
    with pytest.raises(ValidationError, match="unique"):
        select_csv_columns("a,b\n1,2", ["a", "a"])


def test_empty_csv_is_rejected() -> None:
    with pytest.raises(ValidationError):
        inspect_csv("")
