"""CLI integration tests for the Python Learning Lab."""
import json
import pytest
from python_toolkit.cli.app import main

def test_learning_list_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["learn", "list"]) == 0
    output = capsys.readouterr().out
    assert "basics: Python foundations" in output
    assert "modules: Modules, imports, and errors" in output

def test_learning_lesson_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["learn", "lesson", "variables"]) == 0
    output = capsys.readouterr().out
    assert "Variables and basic types" in output
    assert "variables-1" in output

def test_learning_quiz_command_reports_success(
    capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    answers = json.dumps({"basics-1": "b", "basics-2": "#"})
    database = str(tmp_path / "progress.sqlite3")
    assert main(["learn", "--database", database, "quiz", "basics",
                 "--answers", answers]) == 0
    output = capsys.readouterr().out
    assert "Score: 100.0%" in output
    assert "Lesson completed." in output

def test_learning_quiz_command_reports_incomplete(
    capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    database = str(tmp_path / "progress.sqlite3")
    assert main(["learn", "--database", database, "quiz", "basics",
                 "--answers", '{"basics-1":"a"}']) == 0
    output = capsys.readouterr().out
    assert "Correct: 0/2" in output
    assert "Review the lesson" in output

def test_learning_quiz_rejects_invalid_json() -> None:
    with pytest.raises(SystemExit) as result:
        main(["learn", "quiz", "basics", "--answers", "{bad json}"])
    assert result.value.code == 2

def test_learning_quiz_rejects_unknown_exercise() -> None:
    with pytest.raises(SystemExit) as result:
        main(["learn", "quiz", "basics", "--answers", '{"unknown":"x"}'])
    assert result.value.code == 2


def test_learning_progress_export_import_and_settings_cli(
    capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    database = str(tmp_path / "progress.sqlite3")
    backup = str(tmp_path / "backup.json")
    answers = json.dumps({"basics-1": "b", "basics-2": "#"})
    assert main(["learn", "--database", database, "quiz", "basics",
                 "--answers", answers]) == 0
    assert "Saved progress: 1 attempt(s)" in capsys.readouterr().out

    assert main(["learn", "--database", database, "progress"]) == 0
    assert "basics: attempts=1" in capsys.readouterr().out
    assert main(["learn", "--database", database, "next"]) == 0
    assert "Next lesson: variables" in capsys.readouterr().out
    assert main(["learn", "--database", database, "settings", "set",
                 "language", '"fa"']) == 0
    assert main(["learn", "--database", database, "export", backup]) == 0
    assert "Exported progress" in capsys.readouterr().out

    restored = str(tmp_path / "restored.sqlite3")
    assert main(["learn", "--database", restored, "import", backup]) == 0
    assert main(["learn", "--database", restored, "settings", "list"]) == 0
    assert '"language": "fa"' in capsys.readouterr().out

def test_read_only_learning_commands_do_not_create_database(tmp_path) -> None:
    database = str(tmp_path / "unused.sqlite3")
    assert main(["learn", "--database", database, "list"]) == 0
    assert not (tmp_path / "unused.sqlite3").exists()
    assert main(["learn", "--database", database, "lesson", "basics"]) == 0
    assert not (tmp_path / "unused.sqlite3").exists()

