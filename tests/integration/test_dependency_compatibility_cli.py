"""CLI integration test for installed dependency compatibility."""
from python_toolkit.cli.app import main


def test_dependency_compatibility_cli(tmp_path, capsys, monkeypatch):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.11"\ndependencies = ["requests>=2"]\n',
        encoding="utf-8",
    )
    monkeypatch.setattr("importlib.metadata.version", lambda _name: "2.32.0")
    assert main(["dev", "compatibility", str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert '"python_compatible": true' in output
    assert '"compatible": true' in output
