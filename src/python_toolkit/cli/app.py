"""Command-line interface and interactive menu."""

import argparse
import json
import sys
from dataclasses import asdict
from pprint import pprint
from pathlib import Path
from collections.abc import Callable, Sequence

from python_toolkit.core.config import DEFAULT_CONFIG
from python_toolkit.core.errors import ToolkitError, ValidationError
from python_toolkit.core.registry import create_default_registry
from python_toolkit.modules.conversion.converter import convert_units, list_units
from python_toolkit.modules.conversion.temperature import celsius_to_fahrenheit
from python_toolkit.modules.general_tools.age import estimate_age
from python_toolkit.modules.general_tools.random_number import random_integer
from python_toolkit.modules.math_tools.arithmetic import power, root
from python_toolkit.modules.math_tools.calculator import calculate
from python_toolkit.modules.math_tools.geometry import (
    circle_area,
    circle_circumference,
    cuboid_surface_area,
    cuboid_volume,
    cylinder_surface_area,
    cylinder_volume,
    rectangle_area,
    rectangle_perimeter,
    sphere_surface_area,
    sphere_volume,
    square_area,
    square_perimeter,
    triangle_area,
    triangle_perimeter,
)
from python_toolkit.modules.math_tools.percentages import (
    add_percentage,
    percentage_change,
    percentage_of,
)
from python_toolkit.modules.math_tools.ratios import simplify_ratio, split_total
from python_toolkit.modules.text_tools.csv_tools import inspect_csv, select_csv_columns
from python_toolkit.modules.text_tools.json_tools import format_json, validate_json
from python_toolkit.modules.system_tools.system import collect_system_report
from python_toolkit.modules.learning.learning import (
    assess_answers,
    available_lessons,
    get_lesson,
    list_lessons,
)
from python_toolkit.modules.learning.storage import ProgressStore, default_database_path
from python_toolkit.modules.developer import analyze_project, inspect_python_file
from python_toolkit.modules.automation import (
    create_backup,
    preview_backup_restore,
    preview_batch_rename,
    profile_csv,
)
from python_toolkit.cli.localization import translate
from python_toolkit.cli.presentation import color_enabled, style_text
from python_toolkit.modules.file_tools.files import (
    execute_file_operation,
    find_duplicates,
    find_files,
    inspect_directory,
    inspect_path,
    preview_move,
    preview_rename,
)
from python_toolkit.modules.text_tools.text import (
    compare_text,
    find_occurrences,
    normalize_text,
    replace_text,
    text_statistics,
)
from python_toolkit.modules.math_tools.statistics import (
    mean,
    median,
    modes,
    standard_deviation,
    variance,
)


TOOL_REGISTRY = create_default_registry()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=DEFAULT_CONFIG.command_name,
        description=DEFAULT_CONFIG.description,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {DEFAULT_CONFIG.version}")
    parser.add_argument(
        "--language", choices=("en", "fa"), default="en",
        help="Choose interface language for the interactive menu.",
    )
    parser.add_argument(
        "--color", choices=("auto", "always", "never"), default="auto",
        help="Control ANSI color in the interactive menu.",
    )
    subparsers = parser.add_subparsers(dest="command")

    calc = subparsers.add_parser("calc", help="Calculate an arithmetic operation.")
    calc.add_argument("first", type=float)
    calc.add_argument("operator", choices=("+", "-", "*", "/"))
    calc.add_argument("second", type=float)

    power_parser = subparsers.add_parser("power", help="Raise a number to a power.")
    power_parser.add_argument("base", type=float)
    power_parser.add_argument("exponent", type=float)

    root_parser = subparsers.add_parser("root", help="Calculate a real nth root.")
    root_parser.add_argument("value", type=float)
    root_parser.add_argument("--degree", type=int, default=2)

    percent = subparsers.add_parser("percent", help="Percentage calculations.")
    percent_sub = percent.add_subparsers(dest="percent_action", required=True)
    percent_of_parser = percent_sub.add_parser("of", help="Calculate a percentage of a value.")
    percent_of_parser.add_argument("value", type=float)
    percent_of_parser.add_argument("rate", type=float)
    percent_change_parser = percent_sub.add_parser("change", help="Calculate percentage change.")
    percent_change_parser.add_argument("original", type=float)
    percent_change_parser.add_argument("new", type=float)
    percent_add_parser = percent_sub.add_parser("add", help="Increase a value by a percentage.")
    percent_add_parser.add_argument("value", type=float)
    percent_add_parser.add_argument("rate", type=float)

    ratio = subparsers.add_parser("ratio", help="Simplify or split a ratio.")
    ratio_sub = ratio.add_subparsers(dest="ratio_action", required=True)
    simplify = ratio_sub.add_parser("simplify", help="Simplify an integer ratio.")
    simplify.add_argument("first", type=int)
    simplify.add_argument("second", type=int)
    split = ratio_sub.add_parser("split", help="Split a total by a ratio.")
    split.add_argument("first", type=float)
    split.add_argument("second", type=float)
    split.add_argument("total", type=float)

    stats = subparsers.add_parser("stats", help="Calculate descriptive statistics.")
    stats.add_argument("metric", choices=("mean", "median", "mode", "variance", "stddev"))
    stats.add_argument("values", nargs="+", type=float)
    stats.add_argument("--sample", action="store_true", help="Use sample variance or deviation.")

    geometry = subparsers.add_parser("geometry", help="Calculate common geometry measurements.")
    geometry.add_argument(
        "shape",
        choices=(
            "square-area", "square-perimeter", "rectangle-area", "rectangle-perimeter",
            "circle-area", "circle-circumference", "triangle-area", "triangle-perimeter",
            "cuboid-volume",
            "cuboid-surface", "sphere-volume", "sphere-surface", "cylinder-volume",
            "cylinder-surface",
        ),
    )
    geometry.add_argument("dimensions", nargs="+", type=float)

    conversion = subparsers.add_parser("convert", help="Convert between supported units offline.")
    conversion.add_argument("value", type=float)
    conversion.add_argument("source_unit")
    conversion.add_argument("target_unit")
    unit_list = subparsers.add_parser("units", help="List supported conversion units.")
    unit_list.add_argument("category", nargs="?")

    text_parser = subparsers.add_parser("text", help="Text statistics and transformations.")
    text_sub = text_parser.add_subparsers(dest="text_action", required=True)
    text_stats = text_sub.add_parser("stats", help="Show text statistics.")
    text_stats.add_argument("text")
    text_normalize = text_sub.add_parser("normalize", help="Normalize Unicode text.")
    text_normalize.add_argument("text")
    text_normalize.add_argument("--form", choices=("NFC", "NFD", "NFKC", "NFKD"), default="NFC")
    text_normalize.add_argument("--casefold", action="store_true")
    text_normalize.add_argument("--collapse-whitespace", action="store_true")
    text_search = text_sub.add_parser("search", help="Find literal text occurrences.")
    text_search.add_argument("text")
    text_search.add_argument("needle")
    text_search.add_argument("--ignore-case", action="store_true")
    text_replace = text_sub.add_parser("replace", help="Replace literal text.")
    text_replace.add_argument("text")
    text_replace.add_argument("old")
    text_replace.add_argument("new")
    text_replace.add_argument("--ignore-case", action="store_true")
    text_replace.add_argument("--count", type=int, default=-1)
    text_diff = text_sub.add_parser("diff", help="Compare two text values.")
    text_diff.add_argument("first")
    text_diff.add_argument("second")

    json_parser = subparsers.add_parser("json", help="Validate and format JSON.")
    json_sub = json_parser.add_subparsers(dest="json_action", required=True)
    json_validate = json_sub.add_parser("validate", help="Validate strict JSON.")
    json_validate.add_argument("text")
    json_format = json_sub.add_parser("format", help="Pretty-print JSON.")
    json_format.add_argument("text")
    json_format.add_argument("--indent", type=int, default=2)
    json_format.add_argument("--sort-keys", action="store_true")

    csv_parser = subparsers.add_parser("csv", help="Inspect and transform CSV text.")
    csv_sub = csv_parser.add_subparsers(dest="csv_action", required=True)
    csv_inspect = csv_sub.add_parser("inspect", help="Inspect CSV dimensions.")
    csv_inspect.add_argument("text")
    csv_inspect.add_argument("--delimiter", default=",")
    csv_select = csv_sub.add_parser("select", help="Select and reorder CSV columns.")
    csv_select.add_argument("text")
    csv_select.add_argument("columns", nargs="+")
    csv_select.add_argument("--delimiter", default=",")

    temperature = subparsers.add_parser("temperature", help="Convert Celsius to Fahrenheit.")
    temperature.add_argument("celsius", type=float)
    age = subparsers.add_parser("age", help="Estimate age from a birth year.")
    age.add_argument("birth_year", type=int)
    random_parser = subparsers.add_parser("random", help="Generate a random integer.")
    random_parser.add_argument("start", type=int)
    random_parser.add_argument("end", type=int)
    file_parser = subparsers.add_parser("file", help="Inspect and safely organize files.")
    file_sub = file_parser.add_subparsers(dest="file_action", required=True)
    file_inspect = file_sub.add_parser("inspect", help="Inspect a file or directory.")
    file_inspect.add_argument("path")
    file_inspect.add_argument("--shallow", action="store_true")
    file_search = file_sub.add_parser("search", help="Search files by name, extension, and size.")
    file_search.add_argument("path")
    file_search.add_argument("--pattern", default="*")
    file_search.add_argument("--extension", action="append", default=[])
    file_search.add_argument("--min-size", type=int)
    file_search.add_argument("--max-size", type=int)
    file_search.add_argument("--shallow", action="store_true")
    file_duplicates = file_sub.add_parser("duplicates", help="Find identical files by SHA-256.")
    file_duplicates.add_argument("path")
    for action, help_text in (
        ("rename-preview", "Preview a file rename without changing anything."),
        ("rename", "Rename a file after explicit confirmation."),
    ):
        command = file_sub.add_parser(action, help=help_text)
        command.add_argument("source")
        command.add_argument("new_name")
        if action == "rename":
            command.add_argument("--confirm", action="store_true")
    for action, help_text in (
        ("move-preview", "Preview moving a file into a directory."),
        ("move", "Move a file after explicit confirmation."),
    ):
        command = file_sub.add_parser(action, help=help_text)
        command.add_argument("source")
        command.add_argument("destination_directory")
        if action == "move":
            command.add_argument("--confirm", action="store_true")

    system = subparsers.add_parser("system", help="Show read-only system diagnostics.")
    system.add_argument(
        "--section",
        choices=("all", "os", "cpu", "memory", "disk", "network"),
        default="all",
    )
    system.add_argument("--json", action="store_true", help="Print machine-readable JSON.")

    learn = subparsers.add_parser("learn", help="Explore structured Python lessons and quizzes.")
    learn.add_argument("--database", type=Path, default=default_database_path(),
                       help="Local SQLite database path for progress and settings.")
    learn_sub = learn.add_subparsers(dest="learn_action", required=True)
    learn_sub.add_parser("list", help="List the learning curriculum.")
    learn_sub.add_parser("progress", help="Show saved learning progress.")
    learn_sub.add_parser("next", help="Find the next lesson based on saved progress.")
    export_parser = learn_sub.add_parser("export", help="Export progress and settings to JSON.")
    export_parser.add_argument("destination")
    export_parser.add_argument("--overwrite", action="store_true")
    import_parser = learn_sub.add_parser("import", help="Import progress and settings from JSON.")
    import_parser.add_argument("source")
    import_parser.add_argument("--replace", action="store_true",
                               help="Replace saved progress and settings instead of merging.")
    settings_parser = learn_sub.add_parser("settings", help="Read or update local preferences.")
    settings_sub = settings_parser.add_subparsers(dest="settings_action", required=True)
    settings_sub.add_parser("list", help="List saved preferences.")
    setting_set = settings_sub.add_parser("set", help="Set a JSON-compatible preference.")
    setting_set.add_argument("key")
    setting_set.add_argument("value", help="JSON value such as \"dark\" or false.")
    lesson_parser = learn_sub.add_parser("lesson", help="Read a lesson and its exercises.")
    lesson_parser.add_argument("lesson_id")
    quiz_parser = learn_sub.add_parser(
        "quiz", help="Check answers without executing submitted code."
    )
    quiz_parser.add_argument("lesson_id")
    quiz_parser.add_argument(
        "--answers", required=True, help="JSON object mapping exercise IDs to answers."
    )

    developer = subparsers.add_parser("dev", help="Read-only developer inspection tools.")
    developer_sub = developer.add_subparsers(dest="developer_action", required=True)
    inspect_parser = developer_sub.add_parser(
        "inspect", help="Inspect Python syntax and structure without executing source."
    )
    inspect_parser.add_argument("path")
    tree_parser = developer_sub.add_parser(
        "tree", help="Summarize Python files and directories in a project."
    )
    tree_parser.add_argument("path")
    tree_parser.add_argument("--max-files", type=int, default=1000)

    automation = subparsers.add_parser("automation", help="Local-first data and file automation.")
    automation_sub = automation.add_subparsers(dest="automation_action", required=True)
    csv_profile = automation_sub.add_parser(
        "csv-profile", help="Stream and summarize a CSV file."
    )
    csv_profile.add_argument("path")
    rename_preview = automation_sub.add_parser(
        "rename-preview", help="Preview a batch rename without changing files."
    )
    rename_preview.add_argument("directory")
    rename_preview.add_argument("--prefix", default="")
    rename_preview.add_argument("--suffix", default="")
    rename_preview.add_argument("--extension")
    backup = automation_sub.add_parser(
        "backup", help="Create a checksummed ZIP backup after explicit confirmation."
    )
    backup.add_argument("source")
    backup.add_argument("destination")
    backup.add_argument("--confirm", action="store_true")
    backup_verify = automation_sub.add_parser(
        "backup-verify", help="Validate a backup archive without extracting it."
    )
    backup_verify.add_argument("archive")

    tools_parser = subparsers.add_parser("tools", help="Search or list registered tools.")
    tools_parser.add_argument(
        "--search", help="Filter tools by keyword in their key, name, or description."
    )
    return parser


def _geometry_result(shape: str, dimensions: list[float]) -> float:
    operations: dict[str, tuple[Callable[..., float], int]] = {
        "square-area": (square_area, 1),
        "square-perimeter": (square_perimeter, 1),
        "rectangle-area": (rectangle_area, 2),
        "rectangle-perimeter": (rectangle_perimeter, 2),
        "circle-area": (circle_area, 1),
        "circle-circumference": (circle_circumference, 1),
        "triangle-area": (triangle_area, 2),
        "triangle-perimeter": (triangle_perimeter, 3),
        "cuboid-volume": (cuboid_volume, 3),
        "cuboid-surface": (cuboid_surface_area, 3),
        "sphere-volume": (sphere_volume, 1),
        "sphere-surface": (sphere_surface_area, 1),
        "cylinder-volume": (cylinder_volume, 2),
        "cylinder-surface": (cylinder_surface_area, 2),
    }
    operation, expected = operations[shape]
    if len(dimensions) != expected:
        raise ValidationError(f"{shape} requires exactly {expected} dimension value(s).")
    return operation(*dimensions)


def _interactive_calculator() -> None:
    first = float(input("Enter the first number: "))
    operator = input("Choose an operation (+, -, *, /): ").strip()
    second = float(input("Enter the second number: "))
    print("Result:", calculate(first, operator, second))


def _interactive_temperature() -> None:
    celsius = float(input("Enter temperature in Celsius: "))
    print("Temperature in Fahrenheit:", celsius_to_fahrenheit(celsius))


def _interactive_age() -> None:
    birth_year = int(input("Enter your birth year: "))
    print("Your age is about", estimate_age(birth_year), "years.")


def _interactive_random() -> None:
    start = int(input("Enter the start of the range: "))
    end = int(input("Enter the end of the range: "))
    print("Random number:", random_integer(start, end))


def _interactive_math() -> None:
    print("Use direct commands: power, root, percent, ratio, stats, geometry.")
    print("Run 'python -m python_toolkit --help' to see their arguments.")


def _interactive_learn() -> None:
    print("Use direct commands: learn list, learn lesson <id>, learn quiz <id> --answers '<json>'.")
    print("Run 'python -m python_toolkit learn --help' for the complete learning command guide.")


def _run_interactive(language: str = "en", color_mode: str = "auto") -> int:
    use_color = (
        color_mode == "always"
        if color_mode != "auto"
        else color_enabled(sys.stdout)
    )

    def present(value: str, style: str = "bold") -> str:
        return style_text(value, style, enabled=use_color)

    actions: dict[str, Callable[[], None]] = {
        "calc": _interactive_calculator,
        "temperature": _interactive_temperature,
        "age": _interactive_age,
        "random": _interactive_random,
        "learn": _interactive_learn,
        "math": _interactive_math,
        "system": lambda: print(collect_system_report()),
    }
    tools = TOOL_REGISTRY.list_tools()
    while True:
        print()
        print(present(translate("welcome", language)))
        for index, tool in enumerate(tools, start=1):
            print(f"{index}. {tool.name}")
        exit_option = len(tools) + 1
        print(f"{exit_option}. {translate('exit', language)}")
        print("Type 's' to search tools or 'h' for help.")
        try:
            choice = input(f"{translate('choose_tool', language)} (1-{exit_option}): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            print(translate("goodbye", language))
            return 0
        if choice == str(exit_option):
            print(translate("goodbye", language))
            return 0
        if choice.casefold() == "h":
            print(translate("menu_help", language))
            continue
        if choice.casefold() == "s":
            query = input(f"{translate('search_tools', language)}: ").strip().casefold()
            matches = tuple(
                tool
                for tool in tools
                if query in tool.key.casefold()
                or query in tool.name.casefold()
                or query in tool.description.casefold()
            )
            if matches:
                for tool in matches:
                    print(f"{tool.key}: {tool.name} - {tool.description}")
            else:
                print(translate("no_matches", language))
            continue
        try:
            selected_index = int(choice) - 1
        except ValueError:
            print(translate(
                "invalid_choice", language, values={"maximum": exit_option}
            ))
            continue
        if not 0 <= selected_index < len(tools):
            print(f"Invalid choice. Please choose a number from 1 to {exit_option}.")
            continue
        try:
            actions[tools[selected_index].key]()
        except ToolkitError as error:
            print(f"Error: {error}")
        except (ValueError, OverflowError):
            print(translate("enter_valid_value", language))


def main(argv: Sequence[str] | None = None) -> int:
    """Run the interactive menu or a direct command."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        return _run_interactive(args.language, args.color)
    result: object
    try:
        if args.command == "calc":
            result = calculate(args.first, args.operator, args.second)
        elif args.command == "power":
            result = power(args.base, args.exponent)
        elif args.command == "root":
            result = root(args.value, args.degree)
        elif args.command == "percent":
            if args.percent_action == "of":
                result = percentage_of(args.value, args.rate)
            elif args.percent_action == "change":
                result = percentage_change(args.original, args.new)
            else:
                result = add_percentage(args.value, args.rate)
        elif args.command == "ratio":
            result = (
                simplify_ratio(args.first, args.second)
                if args.ratio_action == "simplify"
                else split_total(args.first, args.second, args.total)
            )
        elif args.command == "stats":
            statistics_functions: dict[str, Callable[..., object]] = {
                "mean": mean,
                "median": median,
                "mode": modes,
                "variance": variance,
                "stddev": standard_deviation,
            }
            if args.metric in {"variance", "stddev"}:
                result = statistics_functions[args.metric](args.values, sample=args.sample)
            else:
                result = statistics_functions[args.metric](args.values)
        elif args.command == "geometry":
            result = _geometry_result(args.shape, args.dimensions)
        elif args.command == "convert":
            result = convert_units(args.value, args.source_unit, args.target_unit)
        elif args.command == "units":
            definitions = list_units(args.category)
            for unit in definitions:
                print(f"{unit.category}: {unit.symbol} - {unit.name}")
            return 0
        elif args.command == "text":
            if args.text_action == "stats":
                result = text_statistics(args.text)
                print(
                    f"Characters: {result.character_count}\n"
                    f"Non-whitespace characters: {result.characters_without_whitespace}\n"
                    f"Words: {result.word_count}\n"
                    f"Lines: {result.line_count}\n"
                    f"Unique words: {result.unique_word_count}"
                )
                return 0
            if args.text_action == "normalize":
                result = normalize_text(
                    args.text,
                    unicode_form=args.form,
                    casefold=args.casefold,
                    collapse_whitespace=args.collapse_whitespace,
                )
            elif args.text_action == "search":
                result = find_occurrences(
                    args.text, args.needle, case_sensitive=not args.ignore_case
                )
            elif args.text_action == "replace":
                result = replace_text(
                    args.text,
                    args.old,
                    args.new,
                    case_sensitive=not args.ignore_case,
                    count=args.count,
                )
            else:
                result = compare_text(args.first, args.second)
        elif args.command == "json":
            if args.json_action == "validate":
                validate_json(args.text)
                print("Valid JSON")
                return 0
            result = format_json(args.text, indent=args.indent, sort_keys=args.sort_keys)
        elif args.command == "csv":
            if args.csv_action == "inspect":
                summary = inspect_csv(args.text, delimiter=args.delimiter)
                print(
                    f"Rows: {summary.row_count}\n"
                    f"Columns: {summary.column_count}\n"
                    f"Headers: {', '.join(summary.headers)}"
                )
                return 0
            result = select_csv_columns(
                args.text, args.columns, delimiter=args.delimiter
            )
        elif args.command == "file":
            if args.file_action == "inspect":
                info = inspect_path(args.path)
                if info.is_directory:
                    report = inspect_directory(args.path, recursive=not args.shallow)
                    print(
                        f"Directory: {report.path}\nFiles: {report.file_count}\n"
                        f"Directories: {report.directory_count}\n"
                        f"Total bytes: {report.total_size_bytes}"
                    )
                else:
                    print(
                        f"Path: {info.path}\nFile: {info.is_file}\n"
                        f"Directory: {info.is_directory}\nSymlink: {info.is_symlink}\n"
                        f"Size bytes: {info.size_bytes}\nExtension: {info.suffix}"
                    )
                return 0
            if args.file_action == "search":
                matches = find_files(
                    args.path,
                    pattern=args.pattern,
                    extensions=tuple(args.extension),
                    min_size=args.min_size,
                    max_size=args.max_size,
                    recursive=not args.shallow,
                )
                for item in matches:
                    print(f"{item.size_bytes}\t{item.path}")
                print(f"Matches: {len(matches)}")
                return 0
            if args.file_action == "duplicates":
                groups = find_duplicates(args.path)
                for group in groups:
                    print(f"SHA-256: {group.sha256}\nSize: {group.size_bytes}")
                    for duplicate_path in group.paths:
                        print(f"  {duplicate_path}")
                if not groups:
                    print("No duplicates found.")
                return 0
            if args.file_action in {"rename-preview", "rename"}:
                preview = preview_rename(args.source, args.new_name)
                if args.file_action == "rename-preview":
                    print(
                        f"PREVIEW {preview.operation}: "
                        f"{preview.source} -> {preview.destination}"
                    )
                    return 0
                operation_result = execute_file_operation(preview, confirm=args.confirm)
                print(f"Completed: {operation_result}")
                return 0
            preview = preview_move(args.source, args.destination_directory)
            if args.file_action == "move-preview":
                print(
                    f"PREVIEW {preview.operation}: "
                    f"{preview.source} -> {preview.destination}"
                )
                return 0
            operation_result = execute_file_operation(preview, confirm=args.confirm)
            print(f"Completed: {operation_result}")
            return 0
        elif args.command == "system":
            system_report = collect_system_report()
            if args.section == "all":
                selected = asdict(system_report)
            else:
                selected = asdict(system_report)[args.section]
            if args.json:
                print(json.dumps(selected, ensure_ascii=False, indent=2))
            else:
                pprint(selected, sort_dicts=False)
            return 0
        elif args.command == "learn":
            if args.learn_action == "list":
                for lesson in list_lessons():
                    print(f"{lesson.id}: {lesson.title} [{lesson.level}]")
                    print(f"  {lesson.summary}")
                return 0
            if args.learn_action == "progress":
                progress = ProgressStore(args.database).load_progress()
                if not progress.lessons:
                    print("No saved learning progress yet.")
                for progress_item in progress.lessons:
                    completed = "yes" if progress_item.completed else "no"
                    print(f"{progress_item.lesson_id}: "
                          f"attempts={progress_item.attempts}, "
                          f"best={progress_item.best_score_percent:.1f}%, "
                          f"completed={completed}")
                return 0
            if args.learn_action == "next":
                progress = ProgressStore(args.database).load_progress()
                completed_ids = {
                    item.lesson_id for item in progress.lessons if item.completed
                }
                next_lesson = next(
                    (
                        candidate
                        for candidate in available_lessons(progress)
                        if candidate.id not in completed_ids
                    ),
                    None,
                )
                if next_lesson is None:
                    print("All available lessons are completed.")
                else:
                    print(f"Next lesson: {next_lesson.id} - {next_lesson.title}")
                    print(f"Read it with: python -m python_toolkit learn lesson {next_lesson.id}")
                return 0
            if args.learn_action == "export":
                destination = ProgressStore(args.database).export_json(
                    args.destination, overwrite=args.overwrite
                )
                print(f"Exported progress to {destination}")
                return 0
            if args.learn_action == "import":
                progress = ProgressStore(args.database).import_json(
                    args.source, replace=args.replace
                )
                print(f"Imported progress for {len(progress.lessons)} lesson(s).")
                return 0
            if args.learn_action == "settings":
                store = ProgressStore(args.database)
                if args.settings_action == "list":
                    print(json.dumps(store.get_settings(), ensure_ascii=False, indent=2))
                else:
                    try:
                        value = json.loads(args.value)
                    except json.JSONDecodeError as error:
                        raise ValidationError("Setting value must be valid JSON.") from error
                    store.set_setting(args.key, value)
                    print(f"Saved setting: {args.key}")
                return 0
            lesson = get_lesson(args.lesson_id)
            if args.learn_action == "lesson":
                print(f"{lesson.title} ({lesson.level})")
                print(f"\n{lesson.summary}\n")
                for index, section in enumerate(lesson.sections, start=1):
                    print(f"{index}. {section.heading}")
                    print(f"   {section.content}")
                print("\nExercises:")
                for exercise in lesson.exercises:
                    print(f"- {exercise.id}: {exercise.prompt}")
                    for choice_key, choice_text in exercise.choices:
                        print(f"    {choice_key}) {choice_text}")
                return 0
            try:
                answers = json.loads(args.answers)
            except json.JSONDecodeError as error:
                raise ValidationError("Answers must be a valid JSON object.") from error
            assessment = assess_answers(lesson.id, answers)
            progress = ProgressStore(args.database).record_assessment(assessment)
            print(f"Score: {assessment.score_percent:.1f}%")
            print(f"Correct: {assessment.correct_count}/{assessment.total_count}")
            for assessment_item in assessment.items:
                status = "correct" if assessment_item.is_correct else "incorrect"
                print(f"- {assessment_item.exercise_id}: {status}")
            print("Lesson completed." if assessment.passed else "Review the lesson and try again.")
            saved = next(item for item in progress.lessons if item.lesson_id == lesson.id)
            print(f"Saved progress: {saved.attempts} attempt(s), "
                  f"best {saved.best_score_percent:.1f}%.")
            return 0
        elif args.command == "temperature":
            result = celsius_to_fahrenheit(args.celsius)
        elif args.command == "age":
            result = estimate_age(args.birth_year)
        elif args.command == "random":
            result = random_integer(args.start, args.end)
        elif args.command == "automation":
            if args.automation_action == "csv-profile":
                report = profile_csv(args.path)
            elif args.automation_action == "rename-preview":
                report = preview_batch_rename(
                    args.directory,
                    prefix=args.prefix,
                    suffix=args.suffix,
                    extension=args.extension,
                )
            elif args.automation_action == "backup":
                result = create_backup(args.source, args.destination, confirm=args.confirm)
                print(f"Backup created: {result}")
                return 0
            else:
                report = preview_backup_restore(args.archive)
            print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
            return 0
        elif args.command == "dev":
            if args.developer_action == "inspect":
                report = inspect_python_file(args.path)
            else:
                report = analyze_project(args.path, max_files=args.max_files)
            print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
            return 0
        elif args.command == "tools":
            tools = TOOL_REGISTRY.list_tools()
            if args.search:
                query = args.search.casefold()
                tools = tuple(
                    tool
                    for tool in tools
                    if query in tool.key.casefold()
                    or query in tool.name.casefold()
                    or query in tool.description.casefold()
                )
            if not tools:
                print("No matching tools found.")
                return 0
            for tool in tools:
                print(f"{tool.key}: {tool.name} - {tool.description}")
            return 0
        else:
            return 0
        if isinstance(result, str) and result.endswith("\n"):
            print(result, end="")
        else:
            print(result)
    except ToolkitError as error:
        parser.exit(2, f"Error: {error}\n")
    return 0
