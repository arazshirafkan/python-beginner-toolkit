"""CLI integration tests for the System Toolkit."""

import json

import pytest

from python_toolkit.cli.app import main


def test_system_command_outputs_readable_report(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["system"]) == 0
    output = capsys.readouterr().out
    assert "python_version" in output
    assert "logical_cores" in output


def test_system_command_outputs_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["system", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert "os" in payload
    assert "cpu" in payload
    assert "memory" in payload
    assert "disk" in payload
    assert "network" in payload


def test_system_command_filters_section(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["system", "--section", "cpu", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert "logical_cores" in payload
    assert "python_version" not in payload


def test_system_command_is_registered(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["tools"]) == 0
    assert "system: System diagnostics" in capsys.readouterr().out
