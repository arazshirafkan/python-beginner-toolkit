# Safe local automation workflows

The workflow primitives are local and explicit:

- `next_schedule` advances a bounded interval schedule. It does not register an
  operating-system task or install a background daemon.
- `snapshot_folder` creates a bounded, symlink-free snapshot with SHA-256
  content hashes. Call it periodically from an application or user-owned task.
- `compare_snapshots` reports created, changed, and deleted paths. Truncated
  snapshots are rejected because they cannot produce reliable change events.
- `run_pipeline` accepts only fixed, read-only steps: file hashing, CSV
  profiling, and Python AST inspection. It does not run shell commands,
  submitted scripts, or arbitrary plugin callbacks.

All file paths must refer to existing regular files or directories. File count,
CSV size, row count, and pipeline length are bounded. The current implementation
is a library primitive, not a persistent scheduler service or continuous watcher.
