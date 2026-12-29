"""Tests for bilingual terminal presentation helpers."""
from python_toolkit.cli.presentation import directional_text
from python_toolkit.cli.localization import translate_output


def test_directional_text_preserves_english_output():
    assert directional_text("value 123", "en") == "value 123"


def test_directional_text_isolates_each_persian_output_line():
    expected = "\u2067عدد 123\u2069\n\u2067path/a.py\u2069"
    assert directional_text("عدد 123\npath/a.py", "fa") == expected


def test_directional_text_rejects_non_text_values():
    try:
        directional_text(123, "fa")  # type: ignore[arg-type]
    except TypeError as error:
        assert "text" in str(error)
    else:
        raise AssertionError("non-text output should be rejected")


def test_translate_output_translates_common_labels_and_preserves_newline():
    assert translate_output("Valid JSON\n", "fa") == "JSON معتبر است\n"
    assert translate_output("Score: 80%\n", "fa") == "امتیاز: 80%\n"


def test_translate_output_translates_more_direct_command_labels():
    output = "Rows: 12\nColumns: 4\nBackup created: /tmp/backup.zip\n"
    assert translate_output(output, "fa") == (
        "ردیف‌ها: 12\nستون‌ها: 4\nنسخه پشتیبان ایجاد شد: /tmp/backup.zip\n"
    )
    assert translate_output("Exercises:\nLesson: basics\nAttempts: 3", "fa") == (
        "تمرین‌ها:\nدرس: basics\nتعداد تلاش‌ها: 3"
    )
    assert translate_output("Imported progress for 4 lesson(s).", "fa") == (
        "پیشرفت برای 4 lesson(s)."
    )


def test_translate_output_leaves_structured_json_unchanged():
    payload = '{"rows": 12, "valid": true}'
    assert translate_output(payload, "fa") == payload
