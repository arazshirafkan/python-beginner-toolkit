"""Application configuration tests."""

from python_toolkit import __version__
from python_toolkit.core.config import DEFAULT_CONFIG, AppConfig


def test_default_config_exposes_package_metadata() -> None:
    assert DEFAULT_CONFIG.name == "Python Beginner Toolkit"
    assert DEFAULT_CONFIG.command_name == "python-toolkit"
    assert DEFAULT_CONFIG.version == __version__


def test_custom_config_is_immutable() -> None:
    config = AppConfig(name="Example", command_name="example")
    assert config.name == "Example"
    assert config.command_name == "example"
