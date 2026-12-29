"""Tests for virtual environment discovery and safe structured-data parsing."""

from importlib.util import find_spec

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.developer.structured_data import inspect_xml, validate_yaml
from python_toolkit.modules.developer.virtualenvs import find_virtual_environments


def test_virtual_environment_discovery_reads_metadata_without_modification(tmp_path) -> None:
    environment = tmp_path / ".venv"
    environment.mkdir()
    config = environment / "pyvenv.cfg"
    config.write_text("home = /usr/bin\\nversion = 3.13.1\\n", encoding="utf-8")
    found = find_virtual_environments(tmp_path)
    assert len(found) == 1
    assert found[0].python_home == "/usr/bin"
    assert found[0].version == "3.13.1"
    assert config.exists()


def test_virtual_environment_discovery_skips_symlink_directories(tmp_path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "pyvenv.cfg").write_text("version = 3.12.0\\n", encoding="utf-8")
    root = tmp_path / "project"
    root.mkdir()
    try:
        (root / "linked").symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation unavailable.")
    assert find_virtual_environments(root) == ()


def test_virtual_environment_discovery_rejects_bad_limits(tmp_path) -> None:
    with pytest.raises(ValidationError, match="max_depth"):
        find_virtual_environments(tmp_path, max_depth=99)


def test_xml_inspection_counts_elements_and_attributes() -> None:
    report = inspect_xml("<root id='x'><item/><item key='v'/></root>")
    assert report.root_tag == "root"
    assert report.element_count == 3
    assert report.attribute_count == 2


def test_xml_inspection_rejects_dtd_and_entities() -> None:
    with pytest.raises(ValidationError, match="DTD"):
        inspect_xml("<!DOCTYPE root [<!ENTITY x 'unsafe'>]><root>&x;</root>")


def test_xml_inspection_rejects_malformed_documents() -> None:
    with pytest.raises(ValidationError, match="Invalid XML"):
        inspect_xml("<root>")


def test_yaml_validation_uses_safe_loader_when_available() -> None:
    if find_spec("yaml") is None:
        with pytest.raises(ValidationError, match="optional 'yaml' extra"):
            validate_yaml("name: toolkit")
    else:
        assert validate_yaml("name: toolkit") == {"name": "toolkit"}
        with pytest.raises(ValidationError, match="Invalid YAML"):
            validate_yaml("name: [")
