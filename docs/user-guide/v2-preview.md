# Version 2 Preview: CLI and Desktop Quick Start

This guide describes the in-progress v2 branch. These commands are not part of the released v1.0.0 package until the v2 pull request is reviewed and merged.

## Interactive CLI

Start the interactive menu:

```bash
python-toolkit
```

Choose the language and color behavior:

```bash
python-toolkit --language en --color auto
python-toolkit --language fa --color never
```

Color modes:

- `auto`: use color only for a terminal that supports it.
- `always`: force ANSI color.
- `never`: plain text.
- The `NO_COLOR` environment variable disables color in automatic mode.

Search the registered tool catalogue:

```bash
python-toolkit tools --search developer
```

## Developer Toolkit

Inspect a Python file without importing or executing it:

```bash
python-toolkit dev inspect path/to/example.py
```

Summarize a project:

```bash
python-toolkit dev tree path/to/project --max-files 1000
```

Find virtual environments without changing them:

```bash
python-toolkit dev venvs path/to/project --max-depth 6
```

Inspect XML using the optional hardened parser:

```bash
python-toolkit dev xml document.xml
pip install "python-beginner-toolkit[xml]"
```

Safely parse YAML using the optional safe loader:

```bash
python-toolkit dev yaml document.yaml
pip install "python-beginner-toolkit[yaml]"
```

## Automation Toolkit

Profile a CSV file with bounded streaming:

```bash
python-toolkit automation csv-profile data.csv
```

Preview a rename plan. This command does not change files:

```bash
python-toolkit automation rename-preview ./reports --prefix archived-
```

After reviewing the preview, apply the same plan explicitly:

```bash
python-toolkit automation rename-apply ./reports --prefix archived- --confirm
```

Create a checksummed backup. The destination must not already exist:

```bash
python-toolkit automation backup ./project ./project-backup.zip --confirm
```

Validate a backup without extracting it:

```bash
python-toolkit automation backup-verify ./project-backup.zip
```

The current preview does not extract or restore archive contents. A separate restore workflow with destination preview and explicit approval is still planned.

## Desktop GUI

Launch the optional Tkinter desktop interface:

```bash
python-toolkit-gui
```

Or:

```bash
python -m python_toolkit.gui
```

Tk support must be installed by the operating system. CLI use does not require Tkinter.

## Learning Lab safety

Learning answers are assessed as data. The toolkit does not execute learner-submitted Python source code. The current GUI accepts JSON answer maps for deterministic lesson quizzes.

## Current limitations

- The v2 branch is under development and is not a stable release.
- Persian CLI messages are available for the interactive menu; full RTL terminal behavior and complete bilingual direct-command output are still being validated.
- The desktop GUI is an initial implementation, not yet accessibility- or platform-certified.
- AI provider adapters are not included yet. The code currently defines consent-first contracts only.
- PyPI publication and v2 release remain gated on maintainer-side setup and successful CI.
