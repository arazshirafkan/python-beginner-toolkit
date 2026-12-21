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
    monkeypatch.setattr("builtins.input", lambda _prompt: "6")
    assert main([]) == 0
    assert "Goodbye!" in capsys.readouterr().out


def test_invalid_menu_choices(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["invalid", "0", "6"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    assert main([]) == 0
    assert capsys.readouterr().out.count("Invalid choice") == 2



def test_power_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["power", "2", "3"]) == 0
    assert capsys.readouterr().out.strip() == "8.0"


def test_root_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["root", "27", "--degree", "3"]) == 0
    assert capsys.readouterr().out.strip() == "3.0"


def test_percentage_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["percent", "of", "200", "15"]) == 0
    assert capsys.readouterr().out.strip() == "30.0"


def test_ratio_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["ratio", "simplify", "150", "100"]) == 0
    assert capsys.readouterr().out.strip() == "(3, 2)"


def test_statistics_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["stats", "mean", "1", "2", "3"]) == 0
    assert capsys.readouterr().out.strip() == "2.0"


def test_geometry_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["geometry", "cuboid-volume", "2", "3", "4"]) == 0
    assert capsys.readouterr().out.strip() == "24.0"


def test_geometry_cli_validates_dimension_count() -> None:
    with pytest.raises(SystemExit) as result:
        main(["geometry", "rectangle-area", "2"])
    assert result.value.code == 2


def test_convert_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["convert", "1", "km", "m"]) == 0
    assert capsys.readouterr().out.strip() == "1000.0"


def test_units_command_lists_a_category(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["units", "length"]) == 0
    output = capsys.readouterr().out
    assert "length: km - Kilometre" in output
    assert "mass:" not in output


def test_convert_command_rejects_incompatible_units() -> None:
    with pytest.raises(SystemExit) as result:
        main(["convert", "1", "km", "kg"])
    assert result.value.code == 2
