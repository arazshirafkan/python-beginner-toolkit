"""Tests for dependency-free CLI presentation and localization helpers."""

from io import StringIO

import pytest

from python_toolkit.cli.localization import available_languages, translate
from python_toolkit.cli.presentation import color_enabled, style_text


class _Terminal(StringIO):
    def isatty(self) -> bool:
        return True


def test_color_is_enabled_for_terminal_by_default() -> None:
    assert color_enabled(_Terminal(), {})


def test_no_color_environment_always_disables_color() -> None:
    assert not color_enabled(_Terminal(), {"NO_COLOR": ""})


def test_force_color_can_enable_color_for_redirected_output() -> None:
    assert color_enabled(StringIO(), {"FORCE_COLOR": "1"})


def test_dumb_terminal_disables_color() -> None:
    assert not color_enabled(_Terminal(), {"TERM": "dumb"})


def test_redirected_output_is_plain_text() -> None:
    assert not color_enabled(StringIO(), {})


def test_style_text_preserves_plain_text_when_disabled() -> None:
    assert style_text("hello", "green", enabled=False) == "hello"


def test_style_text_uses_ansi_when_enabled() -> None:
    assert style_text("hello", "green", enabled=True) == "\x1b[32mhello\x1b[0m"


def test_unknown_style_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported"):
        style_text("hello", "blink", enabled=True)


def test_english_and_persian_catalogues_are_available() -> None:
    assert available_languages() == ("en", "fa")
    assert translate("welcome", "en").startswith("Welcome")
    assert "پایتون" in translate("welcome", "fa")


def test_unknown_language_and_key_fall_back_predictably() -> None:
    assert translate("goodbye", "xx") == "Goodbye!"
    assert translate("unknown-key", "fa") == "unknown-key"
