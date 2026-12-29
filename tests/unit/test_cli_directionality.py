"""Tests for bilingual terminal presentation helpers."""
from python_toolkit.cli.presentation import directional_text


def test_directional_text_preserves_english_output():
    assert directional_text("value 123", "en") == "value 123"


def test_directional_text_isolates_each_persian_output_line():
    expected = "\u2067عدد 123\u2069\\n\u2067path/a.py\u2069"
    assert directional_text("عدد 123\\npath/a.py", "fa") == expected


def test_directional_text_rejects_non_text_values():
    try:
        directional_text(123, "fa")  # type: ignore[arg-type]
    except TypeError as error:
        assert "text" in str(error)
    else:
        raise AssertionError("non-text output should be rejected")
