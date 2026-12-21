"""Safe JSON validation and deterministic formatting."""

import json
from typing import Any

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.text_tools.text import MAX_TEXT_CHARS, _validate_text


def _reject_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON constant '{value}' is not allowed.")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key: '{key}'.")
        result[key] = value
    return result


def parse_json(text: str) -> Any:
    """Parse strict JSON, rejecting duplicate keys and NaN/Infinity constants."""
    value = _validate_text(text, "JSON text")
    if not value.strip():
        raise ValidationError("JSON text cannot be empty.")
    try:
        return json.loads(
            value,
            parse_constant=_reject_constant,
            object_pairs_hook=_unique_object,
        )
    except (json.JSONDecodeError, ValueError, RecursionError) as error:
        raise ValidationError(f"Invalid JSON: {error}") from error


def validate_json(text: str) -> bool:
    """Return True for valid strict JSON; malformed input raises ValidationError."""
    parse_json(text)
    return True


def format_json(text: str, *, indent: int = 2, sort_keys: bool = False) -> str:
    """Parse and pretty-print JSON with stable formatting."""
    if isinstance(indent, bool) or not isinstance(indent, int) or not 0 <= indent <= 8:
        raise ValidationError("JSON indentation must be an integer from 0 to 8.")
    value = parse_json(text)
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            indent=indent,
            sort_keys=sort_keys,
        )
    except (TypeError, ValueError, RecursionError) as error:
        raise ValidationError(f"JSON cannot be formatted: {error}") from error
