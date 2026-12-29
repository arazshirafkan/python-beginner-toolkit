# Version 2 CLI workflows

All examples run locally. Add `--language fa` before the command to apply
Persian bidirectional isolation to direct terminal output. The current CLI
translation catalogue is not yet complete for every command/help string.

## Learning Lab

```bash
python -m python_toolkit learn list
python -m python_toolkit learn analytics
python -m python_toolkit learn projects
python -m python_toolkit learn review
python -m python_toolkit learn review-rate basics 4
python -m python_toolkit learn recommend basics --limit 3
```

Review ratings use a 0-5 recall-quality scale. Review cards are stored in the
local progress database. Quiz results also persist per-exercise correct and
attempt counts. The `learn recommend` command uses those counts to prioritize
the weakest exercises deterministically. Guided project briefs unlock only
after their lesson prerequisites are completed.

Project submissions are local metadata records. The toolkit does not upload,
open, or execute learner project files. Use a unique lowercase submission ID:

```bash
python -m python_toolkit learn project-submit cli-task-tracker task-tracker-v1 --summary "Implemented add/list/complete with tests" --artifact-reference "file:///path/to/project"
python -m python_toolkit learn project-submissions
python -m python_toolkit learn project-review task-tracker-v1 --feedback "Improve validation" --scores '{"correctness":30,"validation":18,"design":16,"tests":14,"documentation":9}'
```

Rubric scores must include every criterion for the selected project, with
integer values within each criterion's maximum. Submission history and review
feedback are stored in the local progress database and included in progress
exports.

## Developer tools

```bash
python -m pip install "python-beginner-toolkit[compat]"
python -m python_toolkit dev dependencies .
python -m python_toolkit dev compatibility .
python -m python_toolkit dev inspect src/example.py
```


Offline lockfile auditing checks the package inventory and dependency edges in
`uv.lock`, `poetry.lock`, `pdm.lock`, and `Pipfile.lock`. It reports missing
dependency targets, duplicate normalized package names, and format limitations.
It never contacts an index, installs packages, invokes build backends, or edits
the environment. If more than one supported lockfile exists, choose explicitly:

```bash
python -m python_toolkit dev lock-audit .
python -m python_toolkit dev lock-audit . --lockfile uv.lock
```

This is a lockfile integrity audit, not a version solver. It verifies the
structure and graph represented by the selected file; it does not prove that
declared project constraints are satisfiable or compute upgrade candidates.

A separate resolver preview is available for PEP 621/Poetry and simple
requirements metadata. It is **network-disabled unless explicitly enabled**,
uses only the public PyPI index, requires binary wheels for every package, and
asks pip for a dry-run JSON report. It never installs or changes packages.
Direct URL, VCS, local-path, custom-index, and requirements-option directives
are rejected. Source-only distributions are intentionally unsupported because
their build backends could execute third-party code.

```bash
python -m python_toolkit dev resolve . --network
python -m python_toolkit dev resolve . --network --timeout 90
```

The `--network` flag is mandatory and the timeout is bounded to 5–120 seconds.
The report lists candidate package versions only; it is not an installation
command or a guarantee for other platforms/Python versions.

Dependency inventory is static metadata inspection. Compatibility checks compare declared PEP 440 constraints
with the currently installed environment without network access or package mutation. They are not a
resolver and do not prove compatibility on other operating systems or Python versions.

## Automation

```bash
python -m python_toolkit automation schedule-next daily 86400 2026-01-01T00:00:00+00:00
python -m python_toolkit automation watch-snapshot ./data > before.json
python -m python_toolkit automation watch-snapshot ./data > after.json
python -m python_toolkit automation watch-diff before.json after.json
```

For restart-safe folder polling, use the public API from a small local script:

```python
from python_toolkit.modules.automation import WatchStateStore, snapshot_folder

watch = WatchStateStore(".python-toolkit-watch.json")
events = watch.update(snapshot_folder("./data"))
for event in events:
    print(event.kind, event.relative_path)
```

The state file is atomically replaced and rejects truncated snapshots and
unsafe paths. This stores polling state but does not start a background daemon.

A pipeline configuration is a JSON array containing only fixed read-only steps:

```json
[
  {"step_type": "file-hash", "path": "README.md"},
  {"step_type": "python-inspect", "path": "src/example.py"}
]
```

Run it with `python -m python_toolkit automation pipeline pipeline.json`.
No shell commands or submitted scripts are executed. Scheduling currently
calculates due times only; it does not register OS tasks or run a background
service. Folder watching is snapshot polling, not a daemon.

## Optional Gemini adapter

Install the optional crypto extra only if using Ed25519 extension verification:

```bash
python -m pip install "python-beginner-toolkit[crypto]"
```

The Gemini adapter is a Python API. Create an `AIRequest`, inspect
`preview_ai_context(request)`, obtain explicit user consent, then call
`AIService(GeminiProvider()).ask(request, credential)`. Supply the key from a
local secret manager or environment variable. The key is not stored by the
toolkit. No live request is made by the CLI automatically.
