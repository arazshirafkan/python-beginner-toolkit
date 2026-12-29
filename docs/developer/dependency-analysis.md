# Dependency inventory

Run:

```bash
python -m python_toolkit dev dependencies .
```

The report reads `pyproject.toml` and `requirements*.txt`, extracts declared
constraints, optional groups, Python version requirements, and recognized
lockfile names. It warns about duplicate declarations and missing lockfiles.

This is static metadata inspection. It does not resolve a dependency graph,
query package indexes, install packages, change lockfiles, or guarantee that
version ranges are mutually compatible. A future resolver must be separately
reviewed for network access, package provenance, and supply-chain risks.
