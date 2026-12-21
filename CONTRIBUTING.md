# Contributing

## Development setup

Python 3.11 or newer is required.

~~~bash
python -m venv .venv
python -m pip install -e ".[dev]"
~~~

## Checks before opening a pull request

~~~bash
ruff check src tests
mypy
pytest
~~~

## Guidelines

- Keep domain logic independent from terminal input and output.
- Add or update tests for every behavior change.
- Add type hints to public functions.
- Keep runtime dependencies in the Python standard library unless a strong need is documented.
- Update user documentation when behavior changes.
- Never commit credentials, tokens, personal data, or generated environment files.
