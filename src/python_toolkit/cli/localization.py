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


_OUTPUT_EXACT: dict[str, dict[str, str]] = {
    "fa": {
        "Valid JSON": "JSON معتبر است",
        "No matching tools found.": "ابزاری با این مشخصات پیدا نشد.",
        "No saved learning progress yet.": "هنوز پیشرفت یادگیری ثبت نشده است.",
        "All available lessons are completed.": "همه درس‌های در دسترس تکمیل شده‌اند.",
        "Lesson completed.": "درس تکمیل شد.",
        "Review the lesson and try again.": "درس را مرور کنید و دوباره تلاش کنید.",
        "No duplicates found.": "فایل تکراری پیدا نشد.",
        "No duplicates found": "فایل تکراری پیدا نشد",
        "Exercises:": "تمرین‌ها:",
        "Use direct commands: power, root, percent, ratio, stats, geometry.": (
            "از دستورهای مستقیم power، root، percent، ratio، stats و geometry استفاده کنید."
        ),
        "Run 'python -m python_toolkit --help' to see their arguments.": (
            "برای مشاهده آرگومان‌ها دستور python -m python_toolkit --help را اجرا کنید."
        ),
    }
}

_OUTPUT_PREFIX: dict[str, dict[str, str]] = {
    "fa": {
        "Score: ": "امتیاز: ",
        "Correct: ": "پاسخ درست: ",
        "Next lesson: ": "درس بعدی: ",
        "Read it with: ": "برای مطالعه: ",
        "Saved progress: ": "پیشرفت ذخیره‌شده: ",
        "Backup created: ": "نسخه پشتیبان ایجاد شد: ",
        "Error: ": "خطا: ",
        "Rows: ": "ردیف‌ها: ",
        "Columns: ": "ستون‌ها: ",
        "Words: ": "واژه‌ها: ",
        "Characters: ": "نویسه‌ها: ",
        "Lines: ": "خطوط: ",
        "Unique words: ": "واژه‌های یکتا: ",
        "Result: ": "نتیجه: ",
        "Temperature in Fahrenheit: ": "دما بر حسب فارنهایت: ",
        "Your age is about ": "سن تقریبی شما ",
        "Random number: ": "عدد تصادفی: ",
        "Matches: ": "تعداد تطبیق‌ها: ",
        "SHA-256: ": "SHA-256: ",
        "Size: ": "اندازه: ",
        "Completed: ": "انجام شد: ",
        "Exported progress to ": "پیشرفت در این مسیر صادر شد: ",
        "Imported progress for ": "پیشرفت برای ",
        "Saved setting: ": "تنظیم ذخیره شد: ",
        "PREVIEW ": "پیش‌نمایش ",
        "Lesson: ": "درس: ",
        "Attempt: ": "تلاش: ",
        "Attempts: ": "تعداد تلاش‌ها: ",
        "Best score: ": "بهترین امتیاز: ",
        "Mastery: ": "تسلط: ",
        "Due: ": "موعد مرور: ",
        "Category: ": "دسته‌بندی: ",
        "Version: ": "نسخه: ",
        "Command: ": "دستور: ",
    }
}


def translate_output(text: str, language: str = "en") -> str:
    """Translate common direct-command labels while preserving dynamic values."""
    if not isinstance(text, str):
        raise TypeError("CLI output must be text.")
    if language not in _OUTPUT_EXACT:
        return text
    exact = _OUTPUT_EXACT[language]
    prefixes = _OUTPUT_PREFIX.get(language, {})
    translated_lines: list[str] = []
    lines = text.split("\n")
    has_trailing_newline = len(lines) > 1 and lines[-1] == ""
    if has_trailing_newline:
        lines = lines[:-1]
    for line in lines:
        translated = exact.get(line)
        if translated is None:
            translated = line
            for source, target in prefixes.items():
                if line.startswith(source):
                    translated = target + line[len(source):]
                    break
        translated_lines.append(translated)
    result = "\n".join(translated_lines)
    return result + "\n" if has_trailing_newline else result
