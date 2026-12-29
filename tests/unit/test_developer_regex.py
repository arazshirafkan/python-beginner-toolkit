"""Tests for bounded regular-expression inspection."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.regex_tools import test_regex


def test_regex_returns_bounded_match_details():
    report = test_regex(r"([a-z]+)-(\d+)", "item-12 other-34", max_matches=1)
    assert report.match_count == 1
    assert report.truncated is True
    assert report.matches[0].text == "item-12"
    assert report.matches[0].groups == ("item", "12")


def test_regex_supports_case_insensitive_matching():
    report = test_regex("hello", "HELLO", ignore_case=True)
    assert report.match_count == 1


@pytest.mark.parametrize(
    ("pattern", "text", "max_matches"),
    [
        ("", "text", 10),
        ("x" * 257, "text", 10),
        ("x", "x" * 20_001, 10),
        ("x", "x", 0),
    ],
)
def test_regex_rejects_unbounded_inputs(pattern, text, max_matches):
    with pytest.raises(ValidationError):
        test_regex(pattern, text, max_matches=max_matches)


def test_regex_rejects_invalid_expression():
    with pytest.raises(ValidationError, match="Invalid regular expression"):
        test_regex("(", "text")


def test_regex_interrupts_catastrophic_backtracking():
    with pytest.raises(ValidationError, match="50 ms"):
        test_regex(r"(a+)+$", "a" * 20_000 + "!")
