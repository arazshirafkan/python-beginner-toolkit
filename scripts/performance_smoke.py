"""Small, repeatable performance smoke checks for core text and file operations.

This is not a microbenchmark. It verifies representative workloads complete within a
generous CI budget and prints timings for trend visibility.
"""

from __future__ import annotations

import platform
import tempfile
import time
from pathlib import Path

from python_toolkit.modules.file_tools.files import find_duplicates
from python_toolkit.modules.text_tools.text import (
    find_occurrences,
    normalize_text,
    text_statistics,
)

MAX_SECONDS_PER_CHECK = 30.0


def _measure(label: str, operation: object) -> None:
    started = time.perf_counter()
    operation()  # type: ignore[operator]
    elapsed = time.perf_counter() - started
    print(f"{label}: {elapsed:.3f}s")
    if elapsed > MAX_SECONDS_PER_CHECK:
        raise SystemExit(
            f"{label} exceeded the {MAX_SECONDS_PER_CHECK:.0f}-second smoke budget."
        )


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
        groups: tuple[object, ...] = ()

        def scan_files() -> None:
            nonlocal groups
            groups = find_duplicates(root)

        _measure("streaming duplicate scan (16 files, 256 KiB each)", scan_files)
        if len(groups) != 1 or len(groups[0].paths) != 8:  # type: ignore[attr-defined]
            raise SystemExit("Duplicate scan smoke check returned an unexpected result.")

    print(f"Python: {platform.python_version()} | OS: {platform.platform()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
