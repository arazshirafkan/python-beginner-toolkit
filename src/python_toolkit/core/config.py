"""Application configuration defaults."""

from dataclasses import dataclass

from python_toolkit import __version__


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Immutable application metadata used by the CLI."""

    name: str = "Python Beginner Toolkit"
    command_name: str = "python-toolkit"
    description: str = "A cross-platform collection of beginner-friendly Python tools."
    version: str = __version__


DEFAULT_CONFIG = AppConfig()
