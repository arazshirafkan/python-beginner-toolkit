"""Command-line interface and interactive menu."""

import json
import sys
from pathlib import Path
from dataclasses import asdict
from pprint import pformat
from collections.abc import Callable, Sequence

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
from python_toolkit.modules.learning.adaptive import (
    ReviewState, analyze_learning, due_reviews, list_guided_projects,
    schedule_review, select_adaptive_exercises,
)
from python_toolkit.modules.learning.learning import (
    assess_answers,
    available_lessons,
    get_lesson,
    list_lessons,
)
from python_toolkit.modules.learning.storage import ProgressStore
from python_toolkit.modules.learning.projects import (
    list_submissions, review_submission, submit_project,
)
from python_toolkit.modules.developer import (
    audit_lockfile,
    resolve_dependencies,
    check_installed_compatibility,
    inspect_dependencies,
    analyze_project,
    find_virtual_environments,
    inspect_git_repository,
    inspect_github_repository,
    create_project_scaffold,
    preview_project_scaffold,
    inspect_python_file,
    test_regex,
    inspect_xml_file,
    validate_yaml_file,
)
from python_toolkit.modules.automation import (
    PipelineStep, Schedule, WatchEntry, WatchSnapshot,
    compare_snapshots, next_schedule, run_pipeline, snapshot_folder,
    apply_batch_rename,
    create_backup,
    preview_backup_restore,
    preview_batch_rename,
    restore_backup,
    profile_csv,
)
from python_toolkit.cli.parser import build_parser as _build_parser
from python_toolkit.cli.localization import translate, translate_output
from python_toolkit.cli.presentation import color_enabled, directional_text, style_text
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


def _interactive_developer() -> None:
    print("Use: dev inspect <file>, dev tree <directory>, dev venvs <directory>.")
    print("Structured data: dev xml <file> and dev yaml <file> (optional yaml extra).")
    print("Git: dev git <repository-path> (local, read-only; no fetch or network access).")
    print("Regex: dev regex <pattern> <text> (requires the optional [regex] extra).")
    print("GitHub: dev github <repository> (requires the official gh CLI and gh auth login).")
    print("Scaffolding: dev scaffold-preview <new-directory> --template package|cli|script.")


def _interactive_automation() -> None:
    print("Use: automation csv-profile <file>, automation rename-preview <directory>.")
    print("For changes, review the preview first, then use rename-apply --confirm.")
    print("Backups require automation backup <source> <archive> --confirm.")
    print("Restore: automation restore <archive> <existing-destination> --confirm.")


def _interactive_actions() -> dict[str, Callable[[], None]]:
    return {
        "calc": _interactive_calculator,
        "temperature": _interactive_temperature,
        "age": _interactive_age,
        "random": _interactive_random,
        "learn": _interactive_learn,
        "system": lambda: print(collect_system_report()),
        "math": _interactive_math,
        "dev": _interactive_developer,
        "automation": _interactive_automation,
    }


def _run_interactive(language: str = "en", color_mode: str = "auto") -> int:
    use_color = (
        color_mode == "always"
        if color_mode != "auto"
        else color_enabled(sys.stdout)
    )

    def present(value: str, style: str = "bold") -> str:
        return style_text(value, style, enabled=use_color)

    actions = _interactive_actions()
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

    def emit(*values: object, sep: str = " ", end: str = "\n") -> None:
        rendered = translate_output(sep.join(str(value) for value in values), args.language)
        rendered = directional_text(rendered, args.language)
        sys.stdout.write(rendered + end)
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
                emit(f"{unit.category}: {unit.symbol} - {unit.name}")
            return 0
        elif args.command == "text":
            if args.text_action == "stats":
                result = text_statistics(args.text)
                emit(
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
                emit("Valid JSON")
                return 0
            result = format_json(args.text, indent=args.indent, sort_keys=args.sort_keys)
        elif args.command == "csv":
            if args.csv_action == "inspect":
                summary = inspect_csv(args.text, delimiter=args.delimiter)
                emit(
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
                    emit(
                        f"Directory: {report.path}\nFiles: {report.file_count}\n"
                        f"Directories: {report.directory_count}\n"
                        f"Total bytes: {report.total_size_bytes}"
                    )
                else:
                    emit(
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
                    emit(f"{item.size_bytes}\t{item.path}")
                emit(f"Matches: {len(matches)}")
                return 0
            if args.file_action == "duplicates":
                groups = find_duplicates(args.path)
                for group in groups:
                    emit(f"SHA-256: {group.sha256}\nSize: {group.size_bytes}")
                    for duplicate_path in group.paths:
                        emit(f"  {duplicate_path}")
                if not groups:
                    emit("No duplicates found.")
                return 0
            if args.file_action in {"rename-preview", "rename"}:
                preview = preview_rename(args.source, args.new_name)
                if args.file_action == "rename-preview":
                    emit(
                        f"PREVIEW {preview.operation}: "
                        f"{preview.source} -> {preview.destination}"
                    )
                    return 0
                operation_result = execute_file_operation(preview, confirm=args.confirm)
                emit(f"Completed: {operation_result}")
                return 0
            preview = preview_move(args.source, args.destination_directory)
            if args.file_action == "move-preview":
                emit(
                    f"PREVIEW {preview.operation}: "
                    f"{preview.source} -> {preview.destination}"
                )
                return 0
            operation_result = execute_file_operation(preview, confirm=args.confirm)
            emit(f"Completed: {operation_result}")
            return 0
        elif args.command == "system":
            system_report = collect_system_report()
            if args.section == "all":
                selected = asdict(system_report)
            else:
                selected = asdict(system_report)[args.section]
            if args.json:
                emit(json.dumps(selected, ensure_ascii=False, indent=2))
            else:
                emit(pformat(selected, sort_dicts=False))
            return 0
        elif args.command == "learn":
            if args.learn_action == "list":
                for lesson in list_lessons():
                    emit(f"{lesson.id}: {lesson.title} [{lesson.level}]")
                    emit(f"  {lesson.summary}")
                return 0
            if args.learn_action == "progress":
                progress = ProgressStore(args.database).load_progress()
                if not progress.lessons:
                    emit("No saved learning progress yet.")
                for progress_item in progress.lessons:
                    completed = "yes" if progress_item.completed else "no"
                    emit(f"{progress_item.lesson_id}: "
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
                    emit("All available lessons are completed.")
                else:
                    emit(f"Next lesson: {next_lesson.id} - {next_lesson.title}")
                    emit(f"Read it with: python -m python_toolkit learn lesson {next_lesson.id}")
                return 0
            if args.learn_action == "analytics":
                analytics_report = analyze_learning(
                    ProgressStore(args.database).load_progress()
                )
                emit(json.dumps(asdict(analytics_report), ensure_ascii=False, indent=2))
                return 0
            if args.learn_action == "projects":
                projects = list_guided_projects(ProgressStore(args.database).load_progress())
                emit(json.dumps([asdict(item) for item in projects], ensure_ascii=False, indent=2))
                return 0
            if args.learn_action == "project-submissions":
                submissions = list_submissions(ProgressStore(args.database))
                emit(json.dumps(
                    [asdict(item) for item in submissions],
                    ensure_ascii=False,
                    indent=2,
                ))
                return 0
            if args.learn_action == "project-submit":
                submission = submit_project(
                    ProgressStore(args.database), args.project_id, args.submission_id,
                    args.summary, args.artifact_reference,
                )
                emit(json.dumps(asdict(submission), ensure_ascii=False, indent=2))
                return 0
            if args.learn_action == "project-review":
                try:
                    scores = json.loads(args.scores)
                except json.JSONDecodeError as error:
                    raise ValidationError("Project rubric scores must be valid JSON.") from error
                if not isinstance(scores, dict):
                    raise ValidationError("Project rubric scores must be a JSON object.")
                submission, rubric = review_submission(
                    ProgressStore(args.database), args.submission_id, args.feedback, scores
                )
                emit(json.dumps(
                    {"submission": asdict(submission), "rubric": asdict(rubric)},
                    ensure_ascii=False, indent=2,
                ))
                return 0
            if args.learn_action == "review":
                due = due_reviews(ProgressStore(args.database).load_review_states())
                emit(json.dumps([asdict(item) for item in due], ensure_ascii=False, indent=2))
                return 0
            if args.learn_action == "recommend":
                store = ProgressStore(args.database)
                correct_counts, attempt_counts = store.load_exercise_performance(
                    args.lesson_id
                )
                recommendations = select_adaptive_exercises(
                    args.lesson_id, correct_counts, attempt_counts, limit=args.limit
                )
                emit(json.dumps(
                    [asdict(item) for item in recommendations],
                    ensure_ascii=False,
                    indent=2,
                ))
                return 0
            if args.learn_action == "review-rate":
                store = ProgressStore(args.database)
                previous_review = next(
                    (
                        item for item in store.load_review_states()
                        if item.lesson_id == args.lesson_id
                    ),
                    ReviewState(args.lesson_id),
                )
                updated = schedule_review(previous_review, args.quality)
                store.save_review_state(updated)
                emit(json.dumps(asdict(updated), ensure_ascii=False, indent=2))
                return 0
            if args.learn_action == "export":
                destination = ProgressStore(args.database).export_json(
                    args.destination, overwrite=args.overwrite
                )
                emit(f"Exported progress to {destination}")
                return 0
            if args.learn_action == "import":
                progress = ProgressStore(args.database).import_json(
                    args.source, replace=args.replace
                )
                emit(f"Imported progress for {len(progress.lessons)} lesson(s).")
                return 0
            if args.learn_action == "settings":
                store = ProgressStore(args.database)
                if args.settings_action == "list":
                    emit(json.dumps(store.get_settings(), ensure_ascii=False, indent=2))
                else:
                    try:
                        value = json.loads(args.value)
                    except json.JSONDecodeError as error:
                        raise ValidationError("Setting value must be valid JSON.") from error
                    store.set_setting(args.key, value)
                    emit(f"Saved setting: {args.key}")
                return 0
            lesson = get_lesson(args.lesson_id)
            if args.learn_action == "lesson":
                emit(f"{lesson.title} ({lesson.level})")
                emit(f"\n{lesson.summary}\n")
                for index, section in enumerate(lesson.sections, start=1):
                    emit(f"{index}. {section.heading}")
                    emit(f"   {section.content}")
                emit("\nExercises:")
                for exercise in lesson.exercises:
                    emit(f"- {exercise.id}: {exercise.prompt}")
                    for choice_key, choice_text in exercise.choices:
                        emit(f"    {choice_key}) {choice_text}")
                return 0
            try:
                answers = json.loads(args.answers)
            except json.JSONDecodeError as error:
                raise ValidationError("Answers must be a valid JSON object.") from error
            assessment = assess_answers(lesson.id, answers)
            progress = ProgressStore(args.database).record_assessment(assessment)
            emit(f"Score: {assessment.score_percent:.1f}%")
            emit(f"Correct: {assessment.correct_count}/{assessment.total_count}")
            for assessment_item in assessment.items:
                status = "correct" if assessment_item.is_correct else "incorrect"
                emit(f"- {assessment_item.exercise_id}: {status}")
            emit("Lesson completed." if assessment.passed else "Review the lesson and try again.")
            saved = next(item for item in progress.lessons if item.lesson_id == lesson.id)
            emit(f"Saved progress: {saved.attempts} attempt(s), "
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
                csv_report = profile_csv(args.path)
                emit(json.dumps(asdict(csv_report), ensure_ascii=False, indent=2))
                return 0
            if args.automation_action == "rename-preview":
                rename_report = preview_batch_rename(
                    args.directory,
                    prefix=args.prefix,
                    suffix=args.suffix,
                    extension=args.extension,
                )
                emit(json.dumps(
                    [asdict(item) for item in rename_report], ensure_ascii=False, indent=2
                ))
                return 0
            if args.automation_action == "rename-apply":
                previews = preview_batch_rename(
                    args.directory,
                    prefix=args.prefix,
                    suffix=args.suffix,
                    extension=args.extension,
                )
                emit(json.dumps(
                    [asdict(item) for item in previews], ensure_ascii=False, indent=2
                ))
                applied = apply_batch_rename(previews, confirm=args.confirm)
                emit(json.dumps({"applied": applied}, ensure_ascii=False, indent=2))
                return 0
            if args.automation_action == "schedule-next":
                schedule = next_schedule(
                    Schedule(args.schedule_id, args.interval_seconds, args.next_run_at)
                )
                emit(json.dumps(asdict(schedule), ensure_ascii=False, indent=2))
                return 0
            if args.automation_action == "watch-snapshot":
                snapshot = snapshot_folder(args.directory, max_files=args.max_files)
                emit(json.dumps(asdict(snapshot), ensure_ascii=False, indent=2))
                return 0
            if args.automation_action == "watch-diff":
                try:
                    previous_data = json.loads(Path(args.previous).read_text(encoding="utf-8"))
                    current_data = json.loads(Path(args.current).read_text(encoding="utf-8"))
                    previous_snapshot = WatchSnapshot(
                        previous_data["root"],
                        tuple(WatchEntry(**item) for item in previous_data["entries"]),
                        previous_data["truncated"],
                    )
                    current = WatchSnapshot(
                        current_data["root"],
                        tuple(WatchEntry(**item) for item in current_data["entries"]),
                        current_data["truncated"],
                    )
                except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError) as error:
                    raise ValidationError(f"Unable to read valid snapshot JSON: {error}") from error
                events = compare_snapshots(previous_snapshot, current)
                emit(json.dumps([asdict(item) for item in events], ensure_ascii=False, indent=2))
                return 0
            if args.automation_action == "pipeline":
                try:
                    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
                except (OSError, UnicodeError, json.JSONDecodeError) as error:
                    raise ValidationError(f"Unable to read pipeline JSON: {error}") from error
                if not isinstance(config, list) or any(
                    not isinstance(item, dict) for item in config
                ):
                    raise ValidationError("Pipeline config must be a JSON array of step objects.")
                try:
                    steps = tuple(
                        PipelineStep(item["step_type"], item["path"]) for item in config
                    )
                except (KeyError, TypeError) as error:
                    raise ValidationError(
                        "Each pipeline step needs step_type and path strings."
                    ) from error
                if any(
                    not isinstance(step.step_type, str) or not isinstance(step.path, str)
                    for step in steps
                ):
                    raise ValidationError("Pipeline step fields must be strings.")
                emit(json.dumps(asdict(run_pipeline(steps)), ensure_ascii=False, indent=2))
                return 0
            if args.automation_action == "backup":
                backup_path = create_backup(
                    args.source, args.destination, confirm=args.confirm
                )
                emit(f"Backup created: {backup_path}")
                return 0
            if args.automation_action == "backup-verify":
                backup_report = preview_backup_restore(args.archive)
                emit(json.dumps(asdict(backup_report), ensure_ascii=False, indent=2))
                return 0
            restored = restore_backup(
                args.archive, args.destination, confirm=args.confirm
            )
            emit(json.dumps({"restored": restored}, ensure_ascii=False, indent=2))
            return 0
        elif args.command == "dev":
            if args.developer_action == "inspect":
                inspection = asdict(inspect_python_file(args.path))
                emit(json.dumps(inspection, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "tree":
                project_report = asdict(
                    analyze_project(args.path, max_files=args.max_files)
                )
                emit(json.dumps(project_report, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "venvs":
                environments = [
                    asdict(item) for item in find_virtual_environments(
                        args.path, max_depth=args.max_depth
                    )
                ]
                emit(json.dumps(environments, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "xml":
                xml_report = asdict(inspect_xml_file(args.path))
                emit(json.dumps(xml_report, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "git":
                git_report = asdict(
                    inspect_git_repository(args.path, max_commits=args.max_commits)
                )
                emit(json.dumps(git_report, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "regex":
                regex_report = asdict(
                    test_regex(
                        args.pattern,
                        args.text,
                        ignore_case=args.ignore_case,
                        max_matches=args.max_matches,
                    )
                )
                emit(json.dumps(regex_report, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "dependencies":
                dependency_report = asdict(inspect_dependencies(args.path))
                emit(json.dumps(dependency_report, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "compatibility":
                inventory = inspect_dependencies(args.path)
                compatibility = check_installed_compatibility(inventory)
                emit(json.dumps(asdict(compatibility), ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "lock-audit":
                lock_report = audit_lockfile(args.path, lockfile=args.lockfile)
                emit(json.dumps(asdict(lock_report), ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "resolve":
                resolution = resolve_dependencies(
                    args.path, allow_network=args.network, timeout_seconds=args.timeout
                )
                emit(json.dumps(asdict(resolution), ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "github":
                github_report = asdict(inspect_github_repository(args.path))
                emit(json.dumps(github_report, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "scaffold-preview":
                scaffold_preview = asdict(
                    preview_project_scaffold(args.path, template=args.template)
                )
                emit(json.dumps(scaffold_preview, ensure_ascii=False, indent=2))
                return 0
            if args.developer_action == "scaffold":
                scaffold_plan = preview_project_scaffold(args.path, template=args.template)
                created = create_project_scaffold(scaffold_plan, confirm=args.confirm)
                emit(json.dumps({"created": created}, ensure_ascii=False, indent=2))
                return 0
            emit(pformat(validate_yaml_file(args.path), sort_dicts=False))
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
                emit("No matching tools found.")
                return 0
            for tool in tools:
                emit(f"{tool.key}: {tool.name} - {tool.description}")
            return 0
        else:
            return 0
        if isinstance(result, str) and result.endswith("\n"):
            emit(result, end="")
        else:
            emit(result)
    except ToolkitError as error:
        parser.exit(2, f"Error: {error}\n")
    return 0
