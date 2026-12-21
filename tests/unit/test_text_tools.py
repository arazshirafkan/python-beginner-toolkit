"""Tests for Unicode-aware text operations."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.text_tools.text import (
    compare_text,
    find_occurrences,
    normalize_text,
    replace_text,
    text_statistics,
)


def test_statistics_count_unicode_words_and_lines() -> None:
    result = text_statistics("سلام دنیا\nHello hello!")
    assert result.character_count == 22
    assert result.word_count == 4
    assert result.unique_word_count == 3
    assert result.line_count == 2


def test_statistics_empty_text() -> None:
    result = text_statistics("")
    assert (result.character_count, result.word_count, result.line_count) == (0, 0, 0)


def test_normalization_composes_unicode_and_collapses_spaces() -> None:
    assert normalize_text("  Cafe\u0301   سلام  ", collapse_whitespace=True) == "Café سلام"


def test_normalization_casefold_handles_german_sharp_s() -> None:
    assert normalize_text("Straße", casefold=True) == "strasse"


def test_normalization_rejects_unknown_unicode_form() -> None:
    with pytest.raises(ValidationError):
        normalize_text("text", unicode_form="BAD")


def test_search_returns_overlapping_offsets() -> None:
    assert find_occurrences("banana", "ana") == (1, 3)


def test_search_can_ignore_case() -> None:
    assert find_occurrences("AbAba", "aba", case_sensitive=False) == (0, 2)


def test_search_rejects_empty_needle() -> None:
    with pytest.raises(ValidationError):
        find_occurrences("text", "")


def test_replace_is_literal_and_bounded() -> None:
    assert replace_text("a.b.a.b", ".", "-", count=1) == "a-b.a.b"


def test_replace_case_insensitive() -> None:
    assert replace_text("Hello HELLO", "hello", "hi", case_sensitive=False) == "hi hi"


def test_replace_rejects_invalid_count() -> None:
    with pytest.raises(ValidationError):
        replace_text("abc", "a", "b", count=-2)


def test_compare_returns_unified_diff() -> None:
    result = compare_text("one\ntwo\n", "one\nthree\n")
    assert "--- before" in result
    assert "+++ after" in result
    assert "-two" in result
    assert "+three" in result


def test_text_input_size_is_bounded() -> None:
    with pytest.raises(ValidationError, match="character limit"):
        text_statistics("x" * 5_000_001)

def test_casefold_search_maps_expanding_characters_to_original_offset() -> None:
    assert find_occurrences("Straße", "ss", case_sensitive=False) == (4,)


def test_casefold_replace_handles_expanding_characters() -> None:
    assert replace_text("Straße", "SS", "x", case_sensitive=False) == "Stra xe"
