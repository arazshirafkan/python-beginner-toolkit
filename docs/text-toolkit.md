# Text Toolkit

The Text Toolkit provides pure, Unicode-aware text operations and bounded JSON/CSV helpers. Core functions do not read files, access the network, or modify global state.

## Text operations

- Statistics: character count (Unicode code points), non-whitespace character count, Unicode-aware word count, line count, and unique word count.
- Normalization: NFC, NFD, NFKC, and NFKD; optional Unicode case folding and whitespace collapsing.
- Search: literal substring search with zero-based code-point offsets, overlapping matches, and optional case-insensitive matching.
- Replacement: literal replacement, optional case-insensitive matching, and an explicit replacement limit.
- Comparison: unified line diff with configurable labels.

Case-insensitive search and replacement use Unicode case folding, including expanding mappings such as German sharp s. Offsets refer to positions in the original Python string, not UTF-8 bytes or grapheme clusters.

## JSON

- Validate strict JSON and parse JSON values.
- Pretty-print with configurable indentation and optional sorted keys.
- Preserve non-ASCII characters in formatted output.
- Reject duplicate object keys and non-standard NaN/Infinity constants.

The JSON parser follows the standard JSON data model. It does not evaluate expressions, load files, or execute code.

## CSV

- Inspect the header and row/column counts.
- Select and reorder named columns while preserving field values and correct CSV quoting.
- Support a configurable one-character delimiter.
- Reject blank or duplicate headers, inconsistent row widths, malformed quoting, and unknown selected columns.

CSV operations return strings and metadata only. They never write to disk or interpret spreadsheet formulas.

## Input and resource limits

- Text, JSON, and CSV inputs are limited to 5,000,000 Unicode code points.
- CSV parsing is limited to 100,000 data rows.
- JSON nesting errors and malformed input are converted to the toolkit's ValidationError.
- Text statistics count Unicode code points, not user-perceived grapheme clusters. This distinction matters for combining marks and emoji sequences.

## CLI usage

Quote text containing spaces or newlines according to the shell in use.

~~~bash
python -m python_toolkit text stats "سلام دنیا Hello"
python -m python_toolkit text normalize "  Hello   WORLD " --casefold --collapse-whitespace
python -m python_toolkit text search "Banana" "ana"
python -m python_toolkit text replace "one one" "one" "two" --count 1
python -m python_toolkit text diff "old line" "new line"

python -m python_toolkit json validate '{"ok": true}'
python -m python_toolkit json format '{"name":"سلام","count":2}' --indent 2 --sort-keys

python -m python_toolkit csv inspect $'name,age\nAli,22'
python -m python_toolkit csv select $'name,age\nAli,22' age name
~~~

The CSV CLI examples use Bash-style ANSI-C quoting for embedded newlines. On Windows PowerShell, use a here-string or pass the CSV as a single quoted argument with the appropriate newline characters.

## Python API

~~~python
from python_toolkit.modules.text_tools import (
    find_occurrences,
    format_json,
    inspect_csv,
    normalize_text,
    replace_text,
    text_statistics,
)

stats = text_statistics("سلام دنیا")
normalized = normalize_text("Cafe\u0301", unicode_form="NFC")
positions = find_occurrences("banana", "ana")
pretty = format_json('{"ok":true}')
summary = inspect_csv("name,age\nAli,22")
~~~

All operations are offline and use only the Python standard library.
