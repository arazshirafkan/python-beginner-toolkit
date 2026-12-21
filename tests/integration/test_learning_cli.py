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

def test_learning_quiz_command_reports_success(capsys: pytest.CaptureFixture[str]) -> None:
    answers = json.dumps({"basics-1": "b", "basics-2": "#"})
    assert main(["learn", "quiz", "basics", "--answers", answers]) == 0
    output = capsys.readouterr().out
    assert "Score: 100.0%" in output
    assert "Lesson completed." in output

def test_learning_quiz_command_reports_incomplete(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["learn", "quiz", "basics", "--answers", '{"basics-1":"a"}']) == 0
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
