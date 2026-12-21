# Python Beginner Toolkit

[![CI](https://github.com/arazshirafkan/python-beginner-toolkit/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/arazshirafkan/python-beginner-toolkit/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A cross-platform, terminal-first collection of beginner-friendly Python tools. The project is an installable package and keeps core calculations independent from terminal interaction.

**Current stable release:** 1.0.0

## Features

- **Math Toolkit:** powers, roots, percentages, ratios, descriptive statistics, and 2D/3D geometry.
- **Conversion Toolkit:** offline temperature, length, mass, volume, area, speed, time, pressure, energy, and digital storage conversions.
- **Text Toolkit:** Unicode-aware statistics, normalization, search, replacement, comparison, strict JSON validation/formatting, and CSV inspection/column selection.
- **File Toolkit:** safe file/directory inspection, size reports, SHA-256 duplicate detection, filtered search, and preview-first rename/move.
- **System Toolkit:** read-only operating-system, CPU, memory, disk, and network diagnostics.
- **Python Learning Lab:** structured beginner-to-intermediate lessons, exercises, quizzes, safe answer checking, and local persistent progress.
- Four-operation calculator, Celsius-to-Fahrenheit conversion, age estimate, and random integer generation.
- Explicit in-process tool registry, interactive menu, and direct CLI commands.

## Requirements

- Python 3.11 or newer.
- No mandatory third-party runtime dependencies.

## Install

Clone the repository and install the package:

```bash
git clone https://github.com/arazshirafkan/python-beginner-toolkit.git
cd python-beginner-toolkit
python -m pip install .
```

Pre-built wheel and source archives are published on the [GitHub Releases](https://github.com/arazshirafkan/python-beginner-toolkit/releases) page when a release is available. Download a wheel and install it with `python -m pip install ./python_beginner_toolkit-1.0.0-py3-none-any.whl`.

For development:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

Launch the interactive menu:

```bash
python -m python_toolkit
```

Run direct commands:

```bash
python -m python_toolkit --version
python -m python_toolkit calc 12 + 8
python -m python_toolkit power 2 8
python -m python_toolkit root 27 --degree 3
python -m python_toolkit percent of 200 15
python -m python_toolkit ratio simplify 150 100
python -m python_toolkit stats mean 1 2 3 4
python -m python_toolkit geometry cuboid-volume 2 3 4
python -m python_toolkit convert 1 km mi
python -m python_toolkit units length
python -m python_toolkit text stats "سلام دنیا Hello"
python -m python_toolkit learn list
python -m python_toolkit learn progress
python -m python_toolkit system --section memory --json
python -m python_toolkit file inspect ./downloads
python -m python_toolkit file duplicates ./downloads
```

After installation, the `python-toolkit` console command is available. The original `python main.py` launch command remains supported from a source checkout.

## Development checks

```bash
python -m pip install -e ".[dev]"
ruff check src tests scripts
mypy
pytest
python scripts/performance_smoke.py
```

Security and package checks (CI tools):

```bash
python -m pip install bandit pip-audit build twine
bandit -q -r src -ll
pip-audit
python -m build
python -m twine check dist/*
```

## Documentation

Start with the [documentation index](docs/index.md). It links to the [architecture overview](docs/architecture/overview.md), all toolkit guides, development setup, the [roadmap](docs/roadmap.md), and project policies.

## Security and privacy

This is a local CLI application. Learning progress and preferences are stored locally in SQLite and are not encrypted by the application. File operations have safety checks but are not designed as a security boundary against hostile concurrent processes. Read [SECURITY.md](SECURITY.md) before using file mutation commands or sharing learning backups.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and contribution checks. Please report security vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
