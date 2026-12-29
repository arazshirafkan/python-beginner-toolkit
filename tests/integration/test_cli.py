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
    assert "python-toolkit 1.0.0" in capsys.readouterr().out


def test_interactive_exit(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "10")
    assert main([]) == 0
    assert "Goodbye!" in capsys.readouterr().out


def test_invalid_menu_choices(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["invalid", "0", "10"])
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


def test_text_stats_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["text", "stats", "hello world"]) == 0
    output = capsys.readouterr().out
    assert "Words: 2" in output
    assert "Unique words: 2" in output


def test_text_normalize_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(
        ["text", "normalize", "  Hello   WORLD ", "--casefold", "--collapse-whitespace"]
    ) == 0
    assert capsys.readouterr().out.strip() == "hello world"


def test_text_search_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["text", "search", "Banana", "ana"]) == 0
    assert capsys.readouterr().out.strip() == "(1, 3)"


def test_text_replace_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["text", "replace", "one one", "one", "two", "--count", "1"]) == 0
    assert capsys.readouterr().out.strip() == "two one"


def test_json_validate_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["json", "validate", '{"ok": true}']) == 0
    assert capsys.readouterr().out.strip() == "Valid JSON"


def test_json_format_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["json", "format", '{"a":1}']) == 0
    assert '"a": 1' in capsys.readouterr().out


def test_csv_inspect_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["csv", "inspect", "name,age\nAli,22"]) == 0
    output = capsys.readouterr().out
    assert "Rows: 1" in output
    assert "Columns: 2" in output


def test_csv_select_command(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["csv", "select", "name,age\nAli,22", "age"]) == 0
    assert capsys.readouterr().out == "age\n22\n"

def test_tools_command_searches_case_insensitively(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["tools", "--search", "MEMORY"]) == 0
    output = capsys.readouterr().out
    assert "system: System diagnostics" in output
    assert "calc: Calculator" not in output


def test_tools_command_reports_no_search_matches(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["tools", "--search", "not-a-tool"]) == 0
    assert capsys.readouterr().out.strip() == "No matching tools found."



def test_interactive_learning_menu_item_is_handled(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["5", "10"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([]) == 0
    output = capsys.readouterr().out
    assert "learn list" in output
    assert "Goodbye!" in output


def test_interactive_menu_searches_tools(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["s", "MEMORY", "10"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([]) == 0
    output = capsys.readouterr().out
    assert "system: System diagnostics" in output
    assert "calc: Calculator" not in output
    assert "Goodbye!" in output


def test_interactive_menu_help(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = iter(["h", "10"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([]) == 0
    output = capsys.readouterr().out
    assert "Type 's' to search" in output
    assert "Goodbye!" in output


def test_dev_inspect_command_reports_python_structure(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "example.py"
    source.write_text("def greet(name):\\n    return name\\n", encoding="utf-8")
    assert main(["dev", "inspect", str(source)]) == 0
    output = capsys.readouterr().out
    assert '"function_names": [' in output
    assert '"greet"' in output


def test_dev_tree_command_skips_generated_directories(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("value = 1\\n", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "ignored.py").write_text("value = 2\\n", encoding="utf-8")
    assert main(["dev", "tree", str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert "src/app.py" in output
    assert "ignored.py" not in output


def test_automation_csv_profile_command(tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "numbers.csv"
    source.write_text("label,value\\na,4\\nb,8\\n", encoding="utf-8")
    assert main(["automation", "csv-profile", str(source)]) == 0
    output = capsys.readouterr().out
    assert '"row_count": 2' in output
    assert '"mean": 6.0' in output


def test_automation_rename_preview_does_not_mutate_files(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "notes.txt"
    source.write_text("keep", encoding="utf-8")
    assert main(["automation", "rename-preview", str(tmp_path), "--prefix", "new-"]) == 0
    output = capsys.readouterr().out
    assert "new-notes.txt" in output
    assert source.exists()
    assert not (tmp_path / "new-notes.txt").exists()


def test_automation_backup_requires_confirmation(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "source"
    source.mkdir()
    with pytest.raises(SystemExit) as result:
        main(["automation", "backup", str(source), str(tmp_path / "backup.zip")])
    assert result.value.code == 2
    assert "explicit confirmation" in capsys.readouterr().err


def test_interactive_menu_supports_persian_language(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "10")
    assert main(["--language", "fa", "--color", "never"]) == 0
    output = capsys.readouterr().out
    assert "پایتون" in output
    assert "خروج" in output
    assert "خدانگهدار" in output


def test_interactive_menu_can_force_ansi_color(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("builtins.input", lambda _prompt: "10")
    assert main(["--color", "always"]) == 0
    assert "\\x1b[1m" in capsys.readouterr().out


def test_dev_venvs_command_lists_virtual_environment_metadata(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    environment = tmp_path / ".venv"
    environment.mkdir()
    (environment / "pyvenv.cfg").write_text("version = 3.13.0\\n", encoding="utf-8")
    assert main(["dev", "venvs", str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert ".venv" in output
    assert '"version": "3.13.0"' in output


def test_dev_xml_command_validates_file(tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "document.xml"
    source.write_text("<root><item/></root>", encoding="utf-8")
    assert main(["dev", "xml", str(source)]) == 0
    output = capsys.readouterr().out
    assert '"element_count": 2' in output


def test_dev_yaml_command_reports_optional_dependency_requirement(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    pytest.importorskip("yaml")
    source = tmp_path / "document.yaml"
    source.write_text("name: toolkit\\n", encoding="utf-8")
    assert main(["dev", "yaml", str(source)]) == 0
    assert "toolkit" in capsys.readouterr().out


def test_automation_rename_apply_requires_confirmed_flag(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "draft.txt"
    source.write_text("draft", encoding="utf-8")
    with pytest.raises(SystemExit) as result:
        main(["automation", "rename-apply", str(tmp_path), "--prefix", "final-"])
    assert result.value.code == 2
    assert source.exists()
    assert "explicit confirmation" in capsys.readouterr().err


def test_automation_rename_apply_changes_files_after_confirmation(
    tmp_path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "draft.txt"
    source.write_text("draft", encoding="utf-8")
    assert main([
        "automation", "rename-apply", str(tmp_path), "--prefix", "final-", "--confirm"
    ]) == 0
    output = capsys.readouterr().out
    assert "final-draft.txt" in output
    assert not source.exists()
    assert (tmp_path / "final-draft.txt").read_text(encoding="utf-8") == "draft"
