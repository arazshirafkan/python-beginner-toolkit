"""Unicode-aware, bounded text operations."""

from dataclasses import dataclass
import difflib
import re
import unicodedata

from python_toolkit.core.errors import ValidationError

MAX_TEXT_CHARS = 5_000_000


@dataclass(frozen=True, slots=True)
class TextStatistics:
    """Basic text metrics measured in Unicode code points and whitespace words."""

    character_count: int
    characters_without_whitespace: int
    word_count: int
    line_count: int
    unique_word_count: int


def _validate_text(value: str, label: str = "Text") -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{label} must be a string.")
    if len(value) > MAX_TEXT_CHARS:
        raise ValidationError(f"{label} exceeds the {MAX_TEXT_CHARS:,}-character limit.")
    return value


def normalize_text(
    text: str,
    *,
    unicode_form: str = "NFC",
    casefold: bool = False,
    collapse_whitespace: bool = False,
) -> str:
    """Normalize Unicode and optionally case-fold and collapse whitespace."""
    value = _validate_text(text)
    if unicode_form not in {"NFC", "NFD", "NFKC", "NFKD"}:
        raise ValidationError("Unicode form must be NFC, NFD, NFKC, or NFKD.")
    result = unicodedata.normalize(unicode_form, value)
    if casefold:
        result = result.casefold()
    if collapse_whitespace:
        result = " ".join(result.split())
    return result


def text_statistics(text: str) -> TextStatistics:
    """Return basic metrics without modifying the original text."""
    value = _validate_text(text)
    words = re.findall(r"[^\W_]+(?:['’][^\W_]+)*", value.casefold(), flags=re.UNICODE)
    return TextStatistics(
        character_count=len(value),
        characters_without_whitespace=sum(not char.isspace() for char in value),
        word_count=len(words),
        line_count=len(value.splitlines()),
        unique_word_count=len(set(words)),
    )


def find_occurrences(text: str, needle: str, *, case_sensitive: bool = True) -> tuple[int, ...]:
    """Return zero-based code-point offsets, including overlapping matches."""
    value = _validate_text(text)
    target = _validate_text(needle, "Search text")
    if not target:
        raise ValidationError("Search text cannot be empty.")
    haystack = value if case_sensitive else value.casefold()
    query = target if case_sensitive else target.casefold()
    positions: list[int] = []
    start = 0
    while True:
        index = haystack.find(query, start)
        if index < 0:
            break
        positions.append(index)
        start = index + 1
    return tuple(positions)


def replace_text(
    text: str,
    old: str,
    new: str,
    *,
    case_sensitive: bool = True,
    count: int = -1,
) -> str:
    """Replace literal text; negative count means replace every occurrence."""
    value = _validate_text(text)
    target = _validate_text(old, "Search text")
    replacement = _validate_text(new, "Replacement")
    if not target:
        raise ValidationError("Search text cannot be empty.")
    if isinstance(count, bool) or not isinstance(count, int) or count < -1:
        raise ValidationError("Replacement count must be -1 or a non-negative integer.")
    if case_sensitive:
        return value.replace(target, replacement, count)
    pattern = re.compile(re.escape(target), flags=re.IGNORECASE)
    return pattern.sub(lambda _match: replacement, value, count=0 if count == -1 else count)


def compare_text(
    first: str,
    second: str,
    *,
    from_label: str = "before",
    to_label: str = "after",
) -> str:
    """Return a unified line diff between two text values."""
    left = _validate_text(first, "First text")
    right = _validate_text(second, "Second text")
    if not isinstance(from_label, str) or not isinstance(to_label, str):
        raise ValidationError("Diff labels must be strings.")
    return "".join(
        difflib.unified_diff(
            left.splitlines(keepends=True),
            right.splitlines(keepends=True),
            fromfile=from_label,
            tofile=to_label,
        )
    )
