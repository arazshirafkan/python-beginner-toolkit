"""Tests for strict JSON validation and formatting."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.text_tools.json_tools import format_json, parse_json, validate_json


def test_valid_json_and_unicode_formatting() -> None:
    source = '{"name":"سلام","count":2}'
    assert validate_json(source)
    assert "سلام" in format_json(source)
    assert "\\u" not in format_json(source)


@pytest.mark.parametrize("source", ["", "{", "{'single': 1}", '{"x": NaN}', '{"x": Infinity}'])
def test_invalid_json_is_rejected(source: str) -> None:
    with pytest.raises(ValidationError):
        parse_json(source)


def test_duplicate_json_keys_are_rejected() -> None:
    with pytest.raises(ValidationError, match="Duplicate"):
        parse_json('{"x": 1, "x": 2}')


def test_json_format_can_sort_keys() -> None:
    assert format_json('{"z": 1, "a": 2}', sort_keys=True).splitlines()[1].strip().startswith('"a"')


def test_json_indent_is_bounded() -> None:
    with pytest.raises(ValidationError):
        format_json('{"a":1}', indent=9)


def test_json_non_string_input_is_rejected() -> None:
    with pytest.raises(ValidationError):
        validate_json(None)  # type: ignore[arg-type]
