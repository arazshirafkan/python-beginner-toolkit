"""Bounded CSV inspection and column-selection transformations."""

import csv
import io
from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.text_tools.text import MAX_TEXT_CHARS, _validate_text

MAX_CSV_ROWS = 100_000


@dataclass(frozen=True, slots=True)
class CSVSummary:
    """Metadata about a parsed CSV document."""

    headers: tuple[str, ...]
    row_count: int
    column_count: int


def _parse_csv(text: str, delimiter: str = ",") -> tuple[tuple[str, ...], list[tuple[str, ...]]]:
    value = _validate_text(text, "CSV text")
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in {"\r", "\n", '"'}:
        raise ValidationError("CSV delimiter must be one non-newline, non-quote character.")
    if not value:
        raise ValidationError("CSV text cannot be empty.")
    try:
        reader = csv.reader(io.StringIO(value, newline=""), delimiter=delimiter, strict=True)
        headers_list = next(reader, None)
        if headers_list is None:
            raise ValidationError("CSV must contain a header row.")
        if not headers_list or any(not header.strip() for header in headers_list):
            raise ValidationError("CSV headers cannot be empty.")
        if len(set(headers_list)) != len(headers_list):
            raise ValidationError("CSV headers must be unique.")
        rows: list[tuple[str, ...]] = []
        for row in reader:
            if len(rows) >= MAX_CSV_ROWS:
                raise ValidationError(f"CSV exceeds the {MAX_CSV_ROWS:,}-row limit.")
            if len(row) != len(headers_list):
                raise ValidationError(
                    f"CSV row {reader.line_num} has {len(row)} fields; "
                    f"expected {len(headers_list)}."
                )
            rows.append(tuple(row))
        return tuple(headers_list), rows
    except (csv.Error, UnicodeError) as error:
        raise ValidationError(f"Invalid CSV: {error}") from error


def inspect_csv(text: str, *, delimiter: str = ",") -> CSVSummary:
    """Validate a CSV document and return its header and dimensions."""
    headers, rows = _parse_csv(text, delimiter)
    return CSVSummary(headers, len(rows), len(headers))


def select_csv_columns(
    text: str,
    columns: tuple[str, ...] | list[str],
    *,
    delimiter: str = ",",
) -> str:
    """Select and reorder columns, returning normalized CSV text."""
    headers, rows = _parse_csv(text, delimiter)
    if not isinstance(columns, (tuple, list)) or not columns:
        raise ValidationError("Select at least one CSV column.")
    if any(not isinstance(column, str) for column in columns):
        raise ValidationError("CSV column names must be strings.")
    if len(set(columns)) != len(columns):
        raise ValidationError("CSV column selections must be unique.")
    missing = [column for column in columns if column not in headers]
    if missing:
        raise ValidationError(f"Unknown CSV column(s): {', '.join(missing)}.")
    indexes = [headers.index(column) for column in columns]
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=delimiter, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(tuple(row[index] for index in indexes) for row in rows)
    result = output.getvalue()
    if len(result) > MAX_TEXT_CHARS:
        raise ValidationError("Transformed CSV exceeds the output size limit.")
    return result
