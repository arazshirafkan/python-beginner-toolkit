# Development Setup

## Requirements

- Python 3.11 or newer
- Git

## Install

~~~bash
python -m venv .venv
python -m pip install -e ".[dev]"
~~~

## Run

Interactive menu:

~~~bash
python -m python_toolkit
~~~

Direct commands:

~~~bash
python -m python_toolkit calc 12 + 8
python -m python_toolkit temperature 25
python -m python_toolkit age 2000
python -m python_toolkit random 1 10
python -m python_toolkit tools
python -m python_toolkit --version
~~~

The installed console command is python-toolkit. For compatibility, python main.py still opens the menu from a source checkout.

## Architecture notes

- Application defaults live in core/config.py.
- Built-in tool metadata is registered explicitly in core/registry.py.
- The registry does not dynamically import code or load third-party plugins.
- Feature logic remains independent of terminal input and output.

## Validate changes

~~~bash
ruff check src tests
mypy
pytest
~~~
