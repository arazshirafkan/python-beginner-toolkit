"""Integration tests for the expanded v2 command-line workflows."""
import json

import pytest

from python_toolkit.cli.app import main


def test_learning_review_commands_persist_and_report(tmp_path, capsys):
    database = str(tmp_path / "progress.sqlite3")
    assert main(["learn", "--database", database, "review-rate", "basics", "5"]) == 0
    assert '"lesson_id": "basics"' in capsys.readouterr().out
    assert main(["learn", "--database", database, "review"]) == 0
    assert capsys.readouterr().out.strip() == "[]"
    assert main(["learn", "--database", database, "analytics"]) == 0
    assert '"total_lessons"' in capsys.readouterr().out


def test_dependency_inventory_cli(tmp_path, capsys):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.11"\ndependencies = ["requests>=2"]\n',
        encoding="utf-8",
    )
    assert main(["dev", "dependencies", str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert '"requests"' in output
    assert '">=3.11"' in output


def test_schedule_cli_and_rtl_output(capsys):
    assert main(["automation", "schedule-next", "daily", "86400", "2026-01-01T00:00:00+00:00"]) == 0
    assert '"schedule_id": "daily"' in capsys.readouterr().out
    assert main(["--language", "fa", "calc", "1", "+", "1"]) == 0
    assert "\u2067" in capsys.readouterr().out


def test_pipeline_cli_rejects_shell_steps(tmp_path):
    config = tmp_path / "pipeline.json"
    config.write_text(json.dumps([{"step_type": "shell", "path": "echo unsafe"}]), encoding="utf-8")
    with pytest.raises(SystemExit) as result:
        main(["automation", "pipeline", str(config)])
    assert result.value.code == 2


def test_direct_command_status_is_translated_in_persian(capsys):
    assert main(["--language", "fa", "json", "validate", '{"ok": true}']) == 0
    output = capsys.readouterr().out
    assert "JSON معتبر است" in output
    assert "\u2067" in output



def test_learning_recommendations_use_persisted_exercise_history(tmp_path, capsys):
    database = str(tmp_path / "progress.sqlite3")
    answers = json.dumps({"basics-1": "b", "basics-2": "#"})
    assert main([
        "learn", "--database", database, "quiz", "basics", "--answers", answers
    ]) == 0
    capsys.readouterr()

    assert main([
        "learn", "--database", database, "recommend", "basics", "--limit", "1"
    ]) == 0
    output = capsys.readouterr().out
    assert '"id": "basics-1"' in output


def test_project_submission_cli_round_trip(tmp_path, capsys):
    database = str(tmp_path / "progress.sqlite3")
    assert main([
        "learn", "--database", database, "project-submit", "cli-task-tracker",
        "tracker-v1", "--summary", "Implemented add and list commands with tests.",
        "--artifact-reference", "file:///tmp/tracker",
    ]) == 0
    submitted = json.loads(capsys.readouterr().out)
    assert submitted["status"] == "submitted"

    assert main([
        "learn", "--database", database, "project-review", "tracker-v1",
        "--feedback", "Add stronger validation.",
        "--scores", json.dumps({
            "correctness": 30, "validation": 18, "design": 16,
            "tests": 14, "documentation": 9,
        }),
    ]) == 0
    reviewed = json.loads(capsys.readouterr().out)
    assert reviewed["submission"]["status"] == "reviewed"
    assert reviewed["rubric"]["awarded_points"] == 87

    assert main([
        "learn", "--database", database, "project-submissions"
    ]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert listed[0]["submission_id"] == "tracker-v1"


def test_dependency_lock_audit_cli(tmp_path, capsys):
    (tmp_path / "uv.lock").write_text(
        'version = 1\n'
        '[[package]]\nname = "app"\nversion = "1.0"\n'
        'dependencies = [{ name = "httpx" }]\n'
        '[[package]]\nname = "httpx"\nversion = "0.27.2"\n',
        encoding="utf-8",
    )
    assert main(["dev", "lock-audit", str(tmp_path)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["format"] == "uv"
    assert output["dependency_edges"] == 1
    assert output["unresolved_dependencies"] == []


def test_dependency_resolver_cli_requires_network_opt_in(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\\ndependencies = ["httpx>=0.27"]\\n', encoding="utf-8"
    )
    with pytest.raises(SystemExit) as result:
        main(["dev", "resolve", str(tmp_path)])
    assert result.value.code == 2
