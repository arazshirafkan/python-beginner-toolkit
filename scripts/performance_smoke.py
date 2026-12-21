"""Small, repeatable performance smoke checks for core text and file operations.

This is not a microbenchmark. It verifies representative workloads complete within a
generous CI budget and prints timings for trend visibility.
"""

from __future__ import annotations

import platform
import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

from python_toolkit.modules.file_tools.files import find_duplicates
from python_toolkit.modules.text_tools.text import (
    find_occurrences,
    normalize_text,
    text_statistics,
)

MAX_SECONDS_PER_CHECK = 30.0
_Result = TypeVar("_Result")


def _measure(label: str, operation: Callable[[], _Result]) -> _Result:
    started = time.perf_counter()
    result = operation()
    elapsed = time.perf_counter() - started
    print(f"{label}: {elapsed:.3f}s")
    if elapsed > MAX_SECONDS_PER_CHECK:
        raise SystemExit(
            f"{label} exceeded the {MAX_SECONDS_PER_CHECK:.0f}-second smoke budget."
        )
    return result


def main() -> int:
    text = ("Python toolkit performance smoke سلام دنیا\n" * 8_000)
    _measure(
        "text statistics (about 320k characters)",
        lambda: text_statistics(text),
    )
    _measure(
        "Unicode normalization (about 320k characters)",
        lambda: normalize_text(text, casefold=True, collapse_whitespace=True),
    )
    positions = find_occurrences(text, "toolkit", case_sensitive=False)
    if not positions:
        raise SystemExit("Text search smoke check returned no matches.")

    with tempfile.TemporaryDirectory(prefix="python-toolkit-perf-") as directory:
        root = Path(directory)
        payload = bytes(range(256)) * 1_024
        for index in range(16):
            content = payload if index % 2 == 0 else payload + bytes([index])
            (root / f"sample-{index:02d}.bin").write_bytes(content)
        groups = _measure(
            "streaming duplicate scan (16 files, about 4 MiB total)",
            lambda: find_duplicates(root),
        )
        if len(groups) != 1 or len(groups[0].paths) != 8:
            raise SystemExit("Duplicate scan smoke check returned an unexpected result.")

    print(f"Python: {platform.python_version()} | OS: {platform.platform()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
