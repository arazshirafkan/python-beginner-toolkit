"""Small, dependency-free English and Persian message catalogue."""

from __future__ import annotations

from collections.abc import Mapping

_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "welcome": "Welcome to Python Beginner Toolkit",
        "choose_tool": "Choose a tool",
        "search_tools": "Search tools",
        "no_matches": "No matching tools found.",
        "goodbye": "Goodbye!",
        "lesson_progress": "Learning progress",
        "exit": "Exit",
        "menu_help": (
            "Choose a numbered tool, type 's' to search, or choose Exit. "
            "Use --help for commands."
        ),
        "invalid_choice": "Invalid choice. Choose a number from 1 to {maximum}.",
        "enter_valid_value": "Please enter a valid value.",
    },
    "fa": {
        "welcome": "به جعبه‌ابزار آموزش پایتون خوش آمدید",
        "choose_tool": "یک ابزار انتخاب کنید",
        "search_tools": "جست‌وجوی ابزارها",
        "no_matches": "ابزاری با این مشخصات پیدا نشد.",
        "goodbye": "خدانگهدار!",
        "lesson_progress": "پیشرفت یادگیری",
        "exit": "خروج",
        "menu_help": (
            "یک ابزار را با شماره انتخاب کنید، برای جست‌وجو s و برای خروج گزینه خروج را بزنید. "
            "برای راهنما از --help استفاده کنید."
        ),
        "invalid_choice": "انتخاب نامعتبر است. عددی بین ۱ تا {maximum} وارد کنید.",
        "enter_valid_value": "لطفاً یک مقدار معتبر وارد کنید.",
    },
}


def available_languages() -> tuple[str, ...]:
    """Return the supported language identifiers in stable order."""
    return tuple(_MESSAGES)


def translate(
    key: str,
    language: str = "en",
    *,
    fallback_language: str = "en",
    values: Mapping[str, object] | None = None,
) -> str:
    """Translate a catalogue key with a safe fallback and optional formatting."""
    selected = _MESSAGES.get(language, _MESSAGES.get(fallback_language, _MESSAGES["en"]))
    template = selected.get(key)
    if template is None:
        template = _MESSAGES.get(fallback_language, _MESSAGES["en"]).get(key, key)
    try:
        return template.format_map(dict(values or {}))
    except (KeyError, ValueError) as error:
        raise ValueError(f"Invalid translation values for message '{key}'.") from error
