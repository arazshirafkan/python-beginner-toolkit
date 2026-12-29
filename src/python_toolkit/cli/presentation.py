"""Dependency-free terminal presentation helpers.

These helpers never write to stdout and always preserve plain text when color is
disabled, output is redirected, or NO_COLOR is set.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from typing import TextIO

_ANSI = {
    "reset": "\x1b[0m",
    "bold": "\x1b[1m",
    "red": "\x1b[31m",
    "green": "\x1b[32m",
    "yellow": "\x1b[33m",
    "blue": "\x1b[34m",
    "cyan": "\x1b[36m",
}


def color_enabled(
    stream: TextIO | None = None,
    environ: Mapping[str, str] | None = None,
) -> bool:
    """Return whether ANSI color should be used for the selected output stream."""
    target = stream if stream is not None else sys.stdout
    environment = os.environ if environ is None else environ
    if "NO_COLOR" in environment:
        return False
    if environment.get("FORCE_COLOR", "").strip().casefold() not in ("", "0", "false", "no"):
        return True
    if environment.get("TERM", "").casefold() == "dumb":
        return False
    isatty = getattr(target, "isatty", None)
    return bool(callable(isatty) and isatty())


def style_text(
    text: str,
    style: str,
    *,
    enabled: bool | None = None,
    stream: TextIO | None = None,
    environ: Mapping[str, str] | None = None,
) -> str:
    """Wrap text in a supported ANSI style only when color is enabled."""
    if style not in _ANSI or style == "reset":
        raise ValueError(f"Unsupported terminal style: {style}")
    active = color_enabled(stream, environ) if enabled is None else enabled
    if not active:
        return text
    return f"{_ANSI[style]}{text}{_ANSI['reset']}"


def directional_text(text: str, language: str = "en") -> str:
    """Apply Unicode bidi isolation per line for stable mixed-script terminal output."""
    if not isinstance(text, str):
        raise TypeError("Terminal output must be text.")
    if language == "fa":
        return "\n".join("\u2067" + line + "\u2069" for line in text.split("\n"))
    return text
