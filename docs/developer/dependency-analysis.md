# Dependency inventory

Run:

```bash
python -m python_toolkit dev dependencies .
python -m pip install "python-beginner-toolkit[compat]"
python -m python_toolkit dev compatibility .
```

The report reads `pyproject.toml` and `requirements*.txt`, extracts declared
constraints, optional groups, Python version requirements, and recognized
lockfile names. It warns about duplicate declarations and missing lockfiles.

The compatibility command compares declared Python/package constraints with the currently installed\nenvironment using PEP 440 metadata. It is offline and read-only. This is not a dependency resolver; it does not resolve a dependency graph,
query package indexes, install packages, change lockfiles, or guarantee that
version ranges are mutually compatible. A future resolver must be separately
reviewed for network access, package provenance, and supply-chain risks.
