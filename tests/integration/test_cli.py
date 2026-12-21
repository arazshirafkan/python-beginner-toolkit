"""CLI integration tests."""

import pytest

from python_toolkit.cli.app import main


def test_calc_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["calc", "2", "+", "3"]) == 0
    assert capsys.readouterr().out.strip() == "5.0"


def test_temperature_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["temperature", "0"]) == 0
    assert capsys.readouterr().out.strip() == "32.0"


def test_age_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["age", "2000"]) == 0
    assert capsys.readouterr().out.strip().isdigit()


def test_random_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["random", "7", "7"]) == 0
    assert capsys.readouterr().out.strip() == "7"


def test_tools_command_lists_registered_tools(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["tools"]) == 0
    output = capsys.readouterr().out
    assert "calc: Calculator" in output
    assert "temperature: Celsius to Fahrenheit" in output


def test_version_command(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as result:
        main(["--version"])
    assert result.value.code == 0
    assert "python-toolkit 0.2.0" in capsys.readouterr().out


def test_interactive_exit(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "5")
    assert main([]) == 0
    assert "Goodbye!" in capsys.readouterr().out


def test_invalid_menu_choices(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["invalid", "0", "5"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    assert main([]) == 0
    assert capsys.readouterr().out.count("Invalid choice") == 2
