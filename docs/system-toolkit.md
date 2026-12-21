# System Toolkit

The System Toolkit provides a **read-only** snapshot of local machine diagnostics. It uses Python's standard library and adds no mandatory runtime dependency.

## Commands

```bash
python -m python_toolkit system
python -m python_toolkit system --section cpu
python -m python_toolkit system --section memory --json
python -m python_toolkit system --section disk --json
python -m python_toolkit system --section network
```

Sections are `os`, `cpu`, `memory`, `disk`, and `network`. The default `all` section returns every category. JSON output is suitable for scripts and diagnostics collection.

## Data and portability

- **OS:** operating-system name, release, version, machine architecture, and Python runtime.
- **CPU:** processor label, architecture, and logical core count. Physical-core count and live utilization are intentionally not guessed.
- **Memory:** RAM and swap metrics where the platform exposes them. Unsupported values are JSON `null`.
- **Disk:** usage for discoverable mounted volumes. Volumes that cannot be inspected are skipped.
- **Network:** hostname and interface names only. The command does not scan ports, resolve external hosts, transmit packets, or change network configuration.

Linux memory values are read from `/proc/meminfo`; Windows uses the native `GlobalMemoryStatusEx` API through `ctypes`; other supported Unix-like systems use `os.sysconf` when available. Disk and interface discovery use standard-library facilities and platform files where available.

## Privacy and safety

The command is local and read-only. It does not collect usernames, MAC addresses, IP addresses, process command lines, environment variables, credentials, or network traffic. It does not elevate privileges. Some mounts may be hidden or inaccessible due to operating-system permissions.

Unavailable metrics are represented as `null` rather than fabricated values. Disk mounts that cannot be queried are omitted.
