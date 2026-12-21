# Python Beginner Toolkit

A cross-platform, terminal-first collection of beginner-friendly Python tools. The project is an installable package and keeps core calculations independent from terminal interaction.

## Current tools

- Four-operation calculator
- Celsius-to-Fahrenheit conversion
- Age estimate from a birth year
- Random integer generation within an inclusive range
- Explicit in-process tool registry and application configuration
- Interactive menu and direct CLI commands

## Requirements

- Python 3.11 or newer
- No mandatory third-party runtime dependencies

## Install

~~~bash
python -m pip install -e .
~~~

For development:

~~~bash
python -m pip install -e ".[dev]"
~~~

## Run

~~~bash
python -m python_toolkit
python -m python_toolkit calc 12 + 8
python -m python_toolkit temperature 25
python -m python_toolkit age 2000
python -m python_toolkit random 1 10
python -m python_toolkit tools
python -m python_toolkit --version
~~~

After installation, the python-toolkit command is available. The original python main.py launch command remains supported from a source checkout.

## Quality checks

~~~bash
ruff check src tests
mypy
pytest
~~~

## Documentation

- [Repository assessment](docs/phase-0-assessment.md)
- [Architecture overview](docs/architecture/overview.md)
- [Project roadmap](docs/roadmap.md)
- [Development setup](docs/development/setup.md)
- [Contribution guidelines](CONTRIBUTING.md)

## License

MIT. See LICENSE.
