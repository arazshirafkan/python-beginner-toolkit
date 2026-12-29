# Safe local automation workflows

The workflow primitives are local and explicit:

- `next_schedule` advances a bounded interval schedule. It does not register an
  operating-system task or install a background daemon.
- `snapshot_folder` creates a bounded, symlink-free snapshot with SHA-256
  content hashes. Call it periodically from an application or user-owned task.
- `WatchStateStore` persists complete snapshots as bounded JSON using an
  atomic same-directory replacement. It validates schema, path traversal,
  duplicate paths, checksums, and file bounds when loading state.
- `WatchStateStore.update` compares the latest snapshot with the last saved
  snapshot, returns created/modified/deleted events, and persists the new state.
  A new store instance can resume from the saved snapshot after application restart.
- `compare_snapshots` reports created, changed, and deleted paths. Truncated
  snapshots are rejected because they cannot produce reliable change events.
- `run_pipeline` accepts only fixed, read-only steps: file hashing, CSV
  profiling, and Python AST inspection. It does not run shell commands,
  submitted scripts, or arbitrary plugin callbacks.

All file paths must refer to existing regular files or directories. File count,
snapshot size, CSV size, row count, and pipeline length are bounded. The current
implementation supports persistent polling state, not a continuous background
watcher or operating-system scheduler registration. Scheduling still requires
an explicit user-owned invocation or a future platform adapter.
