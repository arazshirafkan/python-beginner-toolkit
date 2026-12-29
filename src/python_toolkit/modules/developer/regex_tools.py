"""Bounded regular-expression testing using the optional timeout-capable regex engine."""

from __future__ import annotations

from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError

try:
    import regex as regex_engine  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover - exercised in minimal installations
    regex_engine = None

MAX_PATTERN_LENGTH = 256
MAX_TEXT_LENGTH = 20_000
MAX_MATCHES = 1_000
MATCH_TIMEOUT_SECONDS = 0.05


@dataclass(frozen=True, slots=True)
class RegexMatch:
    start: int
    end: int
    text: str
    groups: tuple[str | None, ...]


@dataclass(frozen=True, slots=True)
class RegexReport:
    pattern: str
    input_length: int
    match_count: int
    truncated: bool
    matches: tuple[RegexMatch, ...]


def test_regex(
    pattern: str,
    text: str,
    *,
    ignore_case: bool = False,
    max_matches: int = 100,
) -> RegexReport:
    """Find bounded regex matches; each search is interrupted on timeout."""
    if regex_engine is None:
        raise ValidationError(
            "Regex testing requires the optional dependency. "
            "Install python-beginner-toolkit[regex]."
        )
    if not isinstance(pattern, str) or not pattern or len(pattern) > MAX_PATTERN_LENGTH:
        raise ValidationError("Pattern must contain between 1 and 256 characters.")
    if not isinstance(text, str) or len(text) > MAX_TEXT_LENGTH:
        raise ValidationError("Input text must be a string no longer than 20,000 characters.")
    if type(max_matches) is not int or not 1 <= max_matches <= MAX_MATCHES:
        raise ValidationError("max_matches must be an integer between 1 and 1,000.")
    flags = regex_engine.IGNORECASE if ignore_case else 0
    try:
        compiled = regex_engine.compile(pattern, flags)
        iterator = compiled.finditer(text, timeout=MATCH_TIMEOUT_SECONDS)
        matches: list[RegexMatch] = []
        truncated = False
        for match in iterator:
            if len(matches) >= max_matches:
                truncated = True
                break
            matches.append(
                RegexMatch(
                    start=match.start(),
                    end=match.end(),
                    text=match.group(0)[:500],
                    groups=tuple(
                        None if value is None else value[:500] for value in match.groups()
                    ),
                )
            )
    except TimeoutError as error:
        raise ValidationError(
            "Regex evaluation exceeded the 50 ms safety limit; simplify the pattern or input."
        ) from error
    except regex_engine.error as error:
        raise ValidationError(f"Invalid regular expression: {error}") from error
    return RegexReport(
        pattern=pattern,
        input_length=len(text),
        match_count=len(matches),
        truncated=truncated,
        matches=tuple(matches),
    )
