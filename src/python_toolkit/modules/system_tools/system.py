"""Read-only, cross-platform system diagnostics using the standard library."""

from __future__ import annotations

import os
import platform
import shutil
import socket
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class OSInfo:
    system: str
    release: str
    version: str
    machine: str
    python_version: str
    python_implementation: str


@dataclass(frozen=True, slots=True)
class CPUInfo:
    processor: str | None
    architecture: str
    logical_cores: int | None


@dataclass(frozen=True, slots=True)
class MemoryInfo:
    total_bytes: int | None
    available_bytes: int | None
    used_bytes: int | None
    percent_used: float | None
    swap_total_bytes: int | None
    swap_free_bytes: int | None


@dataclass(frozen=True, slots=True)
class DiskInfo:
    mountpoint: str
    total_bytes: int
    used_bytes: int
    free_bytes: int
    percent_used: float


@dataclass(frozen=True, slots=True)
class NetworkInfo:
    hostname: str
    interfaces: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SystemReport:
    os: OSInfo
    cpu: CPUInfo
    memory: MemoryInfo
    disk: tuple[DiskInfo, ...]
    network: NetworkInfo


def _linux_memory() -> MemoryInfo | None:
    meminfo = Path("/proc/meminfo")
    if not meminfo.is_file():
        return None
    values: dict[str, int] = {}
    try:
        for line in meminfo.read_text(encoding="ascii").splitlines():
            key, separator, raw = line.partition(":")
            if not separator:
                continue
            parts = raw.split()
            if parts:
                values[key] = int(parts[0]) * (1024 if len(parts) > 1 and parts[1] == "kB" else 1)
    except (OSError, UnicodeError, ValueError):
        return None
    total = values.get("MemTotal")
    available = values.get("MemAvailable", values.get("MemFree"))
    if total is None or available is None:
        return None
    available = min(total, available)
    used = max(0, total - available)
    swap_total = values.get("SwapTotal")
    swap_free = values.get("SwapFree")
    return MemoryInfo(
        total, available, used, (used / total * 100) if total else 0.0,
        swap_total, swap_free,
    )


def _windows_memory() -> MemoryInfo | None:
    if os.name != "nt":
        return None
    try:
        import ctypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        windll = getattr(ctypes, "windll", None)
        if windll is None:
            return None
        status = MemoryStatus()
        status.dwLength = ctypes.sizeof(MemoryStatus)
        if not windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return None
        total = int(status.ullTotalPhys)
        available = int(status.ullAvailPhys)
        swap_total = max(0, int(status.ullTotalPageFile) - total)
        # Windows exposes commit-limit availability, not a direct free-pagefile metric.
        swap_free = None
        used = max(0, total - available)
        return MemoryInfo(
            total, available, used, (used / total * 100) if total else 0.0,
            swap_total, swap_free,
        )
    except (AttributeError, OSError, TypeError, ValueError):
        return None


def _sysconf_memory() -> MemoryInfo | None:
    sysconf = getattr(os, "sysconf", None)
    if sysconf is None:
        return None
    try:
        page_size = int(sysconf("SC_PAGE_SIZE"))
        total_pages = int(sysconf("SC_PHYS_PAGES"))
        available_pages = int(sysconf("SC_AVPHYS_PAGES"))
    except (AttributeError, OSError, ValueError):
        return None
    if page_size <= 0 or total_pages <= 0 or available_pages < 0:
        return None
    total = page_size * total_pages
    available = min(total, page_size * available_pages)
    used = max(0, total - available)
    return MemoryInfo(
        total, available, used, (used / total * 100) if total else 0.0, None, None
    )


def collect_memory_info() -> MemoryInfo:
    """Return memory metrics; unsupported values are represented by None."""
    if sys.platform.startswith("linux"):
        result = _linux_memory()
    elif os.name == "nt":
        result = _windows_memory()
    else:
        result = _sysconf_memory()
    return result or MemoryInfo(None, None, None, None, None, None)


def _mountpoints() -> tuple[str, ...]:
    candidates: set[str] = {os.path.abspath(os.sep)}
    if os.name == "nt":
        try:
            import ctypes

            windll = getattr(ctypes, "windll", None)
            if windll is not None:
                mask = int(windll.kernel32.GetLogicalDrives())
            else:
                mask = 0
            for index in range(26):
                if mask & (1 << index):
                    candidates.add(f"{chr(65 + index)}:\\")
        except (AttributeError, OSError):
            pass
    else:
        mounts = Path("/proc/self/mounts")
        if mounts.is_file():
            try:
                for line in mounts.read_text(encoding="utf-8").splitlines():
                    fields = line.split()
                    if len(fields) >= 2:
                        mount = fields[1].replace("\\040", " ").replace("\\011", "\t")
                        candidates.add(mount)
            except OSError:
                pass
        volumes = Path("/Volumes")
        if volumes.is_dir():
            try:
                candidates.update(str(item) for item in volumes.iterdir() if item.is_dir())
            except OSError:
                pass
    return tuple(sorted(candidates))


def collect_disk_info() -> tuple[DiskInfo, ...]:
    """Return usage for discoverable mounted volumes; inaccessible mounts are skipped."""
    results: list[DiskInfo] = []
    for mountpoint in _mountpoints():
        try:
            usage = shutil.disk_usage(mountpoint)
        except (OSError, ValueError):
            continue
        percent = usage.used / usage.total * 100 if usage.total else 0.0
        results.append(
            DiskInfo(mountpoint, usage.total, usage.used, usage.free, percent)
        )
    return tuple(results)


def collect_network_info() -> NetworkInfo:
    """Return local hostname and interface names without sending network traffic."""
    try:
        interfaces = tuple(sorted(name for _, name in socket.if_nameindex()))
    except (AttributeError, OSError):
        interfaces = ()
    try:
        hostname = socket.gethostname()
    except OSError:
        hostname = "unknown"
    return NetworkInfo(hostname, interfaces)


def collect_system_report() -> SystemReport:
    """Collect a read-only snapshot of available system diagnostics."""
    return SystemReport(
        os=OSInfo(
            system=platform.system() or "unknown",
            release=platform.release() or "unknown",
            version=platform.version() or "unknown",
            machine=platform.machine() or "unknown",
            python_version=platform.python_version(),
            python_implementation=platform.python_implementation(),
        ),
        cpu=CPUInfo(
            processor=platform.processor() or None,
            architecture=platform.machine() or "unknown",
            logical_cores=os.cpu_count(),
        ),
        memory=collect_memory_info(),
        disk=collect_disk_info(),
        network=collect_network_info(),
    )


def report_to_dict(report: SystemReport) -> dict[str, Any]:
    """Convert a report to JSON-serializable built-in values."""
    return asdict(report)
