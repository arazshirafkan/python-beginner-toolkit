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
ruff check src tests scripts
python scripts/performance_smoke.py
~~~

Optional release-hardening checks:

~~~bash
python -m pip install bandit pip-audit build twine
bandit -q -r src -ll
pip-audit
python -m build
python -m twine check dist/*
~~~

## Guidelines

- Keep domain logic independent from terminal input and output.
- Add or update tests for every behavior change.
- Add type hints to public functions.
- Keep runtime dependencies in the Python standard library unless a strong need is documented.
- Update user documentation when behavior changes.
- Never commit credentials, tokens, personal data, or generated environment files.


See [SECURITY.md](SECURITY.md) for vulnerability reporting and [the quality guide](docs/security-quality.md) for the cross-platform CI matrix and release-hardening checks.
