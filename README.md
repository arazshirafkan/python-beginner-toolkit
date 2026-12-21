# Python Beginner Toolkit

A cross-platform, terminal-first collection of beginner-friendly Python tools. The project is an installable package and keeps core calculations independent from terminal interaction.

## Current tools

- Extended Math Toolkit: powers, roots, percentages, ratios, descriptive statistics, and 2D/3D geometry
- Conversion Toolkit: offline temperature, length, mass, volume, area, speed, time, pressure, energy, and digital storage conversions
- Text Toolkit: Unicode-aware statistics, normalization, search, replacement, comparison, strict JSON validation/formatting, and CSV inspection/column selection
- File Toolkit: safe file/directory inspection, size reports, SHA-256 duplicate detection, filtered search, and preview-first rename/move
- System Toolkit: read-only operating-system, CPU, memory, disk, and network diagnostics
- Python Learning Lab: structured beginner-to-intermediate lessons, exercises, quizzes, safe answer checking, and local persistent progress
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
python -m python_toolkit power 2 8
python -m python_toolkit root 27 --degree 3
python -m python_toolkit percent of 200 15
python -m python_toolkit ratio simplify 150 100
python -m python_toolkit stats mean 1 2 3 4
python -m python_toolkit geometry cuboid-volume 2 3 4
python -m python_toolkit convert 1 km mi
python -m python_toolkit convert 32 F C
python -m python_toolkit units length
python -m python_toolkit text stats "سلام دنیا Hello"
python -m python_toolkit learn list
python -m python_toolkit learn lesson basics
python -m python_toolkit learn quiz basics --answers '{"basics-1":"b","basics-2":"#"}'
python -m python_toolkit learn progress
python -m python_toolkit learn next
python -m python_toolkit learn settings set language '"fa"'
python -m python_toolkit learn export ./learning-backup.json
python -m python_toolkit learn import ./learning-backup.json
python -m python_toolkit system
python -m python_toolkit system --section memory --json
python -m python_toolkit file inspect ./downloads
python -m python_toolkit file search ./downloads --extension pdf --min-size 1024
python -m python_toolkit file duplicates ./downloads
python -m python_toolkit file rename-preview ./draft.txt final.txt
python -m python_toolkit file rename ./draft.txt final.txt --confirm
python -m python_toolkit text normalize " Hello  WORLD " --casefold --collapse-whitespace
python -m python_toolkit json validate '{"ok": true}'
python -m python_toolkit temperature 25
python -m python_toolkit age 2000
python -m python_toolkit random 1 10
python -m python_toolkit tools
python -m python_toolkit tools --search memory
python -m python_toolkit tools --search learning
python -m python_toolkit --version
~~~

After installation, the python-toolkit command is available. The original python main.py launch command remains supported from a source checkout.

## Quality checks

~~~bash
ruff check src tests
mypy
pytest
ruff check src tests scripts
mypy
python scripts/performance_smoke.py
~~~

Security and package checks (CI tools):

~~~bash
python -m pip install bandit pip-audit build twine
bandit -q -r src -ll
pip-audit
python -m build
python -m twine check dist/*
~~~

## Documentation

- [Repository assessment](docs/phase-0-assessment.md)
- [Architecture overview](docs/architecture/overview.md)
- [Math Toolkit formulas and usage](docs/math-toolkit.md)
- [Conversion Toolkit units and usage](docs/conversion-toolkit.md)
- [Text Toolkit operations and usage](docs/text-toolkit.md)
- [File Toolkit operations and safety](docs/file-toolkit.md)
- [System Toolkit diagnostics](docs/system-toolkit.md)
- [Python Learning Lab curriculum and usage](docs/python-learning-lab.md)
- [Learning progress, preferences, backup, and restore](docs/learning-progress.md)
- [Project roadmap](docs/roadmap.md)
- [Development setup](docs/development/setup.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Security, quality, and compatibility checks](docs/security-quality.md)

## License

MIT. See LICENSE.
