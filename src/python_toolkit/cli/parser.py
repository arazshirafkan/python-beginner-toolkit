"""Argument parser construction kept separate from command execution."""

import argparse
from pathlib import Path

from python_toolkit.core.config import DEFAULT_CONFIG
from python_toolkit.modules.learning.storage import default_database_path


def build_parser() -> argparse.ArgumentParser:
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

    learn_sub.add_parser("analytics", help="Show learning completion and revision analytics.")
    learn_sub.add_parser("projects", help="List guided projects unlocked by completed lessons.")
    learn_sub.add_parser(
        "project-submissions", help="List locally saved guided-project submissions and feedback."
    )
    project_submit = learn_sub.add_parser(
        "project-submit", help="Save a project summary and optional artifact reference locally."
    )
    project_submit.add_argument("project_id")
    project_submit.add_argument("submission_id")
    project_submit.add_argument("--summary", required=True)
    project_submit.add_argument("--artifact-reference", default="")
    project_review = learn_sub.add_parser(
        "project-review", help="Attach rubric scores and feedback to a saved submission."
    )
    project_review.add_argument("submission_id")
    project_review.add_argument("--feedback", default="")
    project_review.add_argument(
        "--scores", required=True, help="JSON object mapping rubric criteria to integer scores."
    )
    learn_sub.add_parser("review", help="List adaptive-review cards that are due.")
    review_rate = learn_sub.add_parser(
        "review-rate", help="Rate recall quality from 0 to 5 and schedule the next review."
    )
    review_rate.add_argument("lesson_id")
    review_rate.add_argument("quality", type=int, choices=range(0, 6))
    recommend = learn_sub.add_parser(
        "recommend", help="Recommend exercises using saved per-exercise performance."
    )
    recommend.add_argument("lesson_id")
    recommend.add_argument("--limit", type=int, default=3)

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
    venv_parser = developer_sub.add_parser(
        "venvs", help="Find local Python virtual environments without modifying them."
    )
    venv_parser.add_argument("path")
    venv_parser.add_argument("--max-depth", type=int, default=6)
    xml_parser = developer_sub.add_parser(
        "xml", help="Validate and summarize a bounded XML file."
    )
    xml_parser.add_argument("path")
    yaml_parser = developer_sub.add_parser(
        "yaml", help="Safely parse a YAML file using the optional yaml extra."
    )
    yaml_parser.add_argument("path")
    git_parser = developer_sub.add_parser(
        "git", help="Summarize local Git status and recent history without network access."
    )
    git_parser.add_argument("path")
    git_parser.add_argument("--max-commits", type=int, default=10)
    regex_parser = developer_sub.add_parser(
        "regex", help="Test a regular expression with a strict execution timeout."
    )
    regex_parser.add_argument("pattern")
    regex_parser.add_argument("text")
    regex_parser.add_argument("--ignore-case", action="store_true")
    regex_parser.add_argument("--max-matches", type=int, default=100)
    dependency_parser = developer_sub.add_parser(
        "dependencies", help="Inventory declared project dependencies and version constraints."
    )
    dependency_parser.add_argument("path")
    compatibility_parser = developer_sub.add_parser(
        "compatibility", help="Compare declared constraints with installed package versions."
    )
    compatibility_parser.add_argument("path")
    lock_audit_parser = developer_sub.add_parser(
        "lock-audit", help="Audit a supported lockfile graph without network or package changes."
    )
    lock_audit_parser.add_argument("path")
    lock_audit_parser.add_argument(
        "--lockfile", choices=("uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock")
    )
    resolve_parser = developer_sub.add_parser(
        "resolve", help="Preview a binary-wheel dependency resolution; network access requires --network."
    )
    resolve_parser.add_argument("path")
    resolve_parser.add_argument(
        "--network", action="store_true",
        help="Explicitly allow a bounded query to the public PyPI index; nothing is installed.",
    )
    resolve_parser.add_argument("--timeout", type=int, default=60)
    github_parser = developer_sub.add_parser(
        "github", help="Read GitHub repository metadata using the official gh CLI."
    )
    github_parser.add_argument("path")
    for action, description in (
        ("scaffold-preview", "Preview a fixed Python project template without writing files."),
        ("scaffold", "Create a reviewed project template after explicit confirmation."),
    ):
        scaffold_parser = developer_sub.add_parser(action, help=description)
        scaffold_parser.add_argument("path")
        scaffold_parser.add_argument(
            "--template", choices=("script", "package", "cli"), default="package"
        )
        if action == "scaffold":
            scaffold_parser.add_argument("--confirm", action="store_true")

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
    rename_apply = automation_sub.add_parser(
        "rename-apply", help="Apply a reviewed batch rename plan with --confirm."
    )
    rename_apply.add_argument("directory")
    rename_apply.add_argument("--prefix", default="")
    rename_apply.add_argument("--suffix", default="")
    rename_apply.add_argument("--extension")
    rename_apply.add_argument("--confirm", action="store_true")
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
    schedule_next = automation_sub.add_parser(
        "schedule-next", help="Calculate the next run time for a bounded interval schedule."
    )
    schedule_next.add_argument("schedule_id")
    schedule_next.add_argument("interval_seconds", type=int)
    schedule_next.add_argument("next_run_at")
    watch_snapshot = automation_sub.add_parser(
        "watch-snapshot", help="Create a bounded folder snapshot with content hashes."
    )
    watch_snapshot.add_argument("directory")
    watch_snapshot.add_argument("--max-files", type=int, default=5000)
    watch_diff = automation_sub.add_parser(
        "watch-diff", help="Compare two previously saved folder snapshot JSON files."
    )
    watch_diff.add_argument("previous")
    watch_diff.add_argument("current")
    pipeline = automation_sub.add_parser(
        "pipeline", help="Run fixed read-only pipeline steps from a JSON configuration."
    )
    pipeline.add_argument("config")
    backup_restore = automation_sub.add_parser(
        "restore", help="Restore a verified backup after explicit confirmation."
    )
    backup_restore.add_argument("archive")
    backup_restore.add_argument("destination")
    backup_restore.add_argument("--confirm", action="store_true")

    tools_parser = subparsers.add_parser("tools", help="Search or list registered tools.")
    tools_parser.add_argument(
        "--search", help="Filter tools by keyword in their key, name, or description."
    )
    return parser

