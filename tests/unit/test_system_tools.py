"""Tests for read-only system diagnostics."""

import json
from dataclasses import asdict
from unittest.mock import patch

from python_toolkit.modules.system_tools import system


def test_collect_system_report_has_expected_sections() -> None:
    report = system.collect_system_report()
    assert report.os.system
    assert report.os.python_version
    assert report.cpu.logical_cores is None or report.cpu.logical_cores >= 1
    assert isinstance(report.disk, tuple)
    assert report.network.hostname


def test_memory_metrics_are_non_negative_or_unavailable() -> None:
    memory = system.collect_memory_info()
    values = (
        memory.total_bytes, memory.available_bytes, memory.used_bytes,
        memory.swap_total_bytes, memory.swap_free_bytes,
    )
    assert all(value is None or value >= 0 for value in values)
    if memory.total_bytes is not None and memory.available_bytes is not None:
        assert memory.available_bytes <= memory.total_bytes


def test_linux_meminfo_parser_converts_kilobytes(tmp_path) -> None:
    meminfo = tmp_path / "meminfo"
    meminfo.write_text(
        "MemTotal: 1000 kB\nMemAvailable: 250 kB\nSwapTotal: 500 kB\nSwapFree: 125 kB\n",
        encoding="ascii",
    )
    with patch.object(system, "Path", side_effect=lambda value: meminfo if value == "/proc/meminfo" else system.Path(value)):
        result = system._linux_memory()
    assert result is not None
    assert result.total_bytes == 1_024_000
    assert result.available_bytes == 256_000
    assert result.used_bytes == 768_000
    assert result.swap_total_bytes == 512_000


def test_linux_meminfo_invalid_content_is_unavailable(tmp_path) -> None:
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal: invalid kB\n", encoding="ascii")
    with patch.object(system, "Path", return_value=meminfo):
        assert system._linux_memory() is None


def test_sysconf_memory_handles_unsupported_platform() -> None:
    with patch.object(system.os, "sysconf", side_effect=ValueError):
        assert system._sysconf_memory() is None


def test_sysconf_memory_calculates_bytes() -> None:
    values = {"SC_PAGE_SIZE": 4096, "SC_PHYS_PAGES": 100, "SC_AVPHYS_PAGES": 25}
    with patch.object(system.os, "sysconf", side_effect=lambda key: values[key]):
        result = system._sysconf_memory()
    assert result is not None
    assert result.total_bytes == 409600
    assert result.available_bytes == 102400
    assert result.percent_used == 75.0


def test_memory_fallback_is_explicitly_unavailable() -> None:
    with patch.object(system.sys, "platform", "unknown"), patch.object(
        system.os, "name", "unknown"
    ), patch.object(system, "_sysconf_memory", return_value=None):
        result = system.collect_memory_info()
    assert result.total_bytes is None
    assert result.percent_used is None


def test_disk_collection_skips_inaccessible_mounts() -> None:
    with patch.object(system, "_mountpoints", return_value=("/bad",)), patch(
        "shutil.disk_usage", side_effect=OSError
    ):
        assert system.collect_disk_info() == ()


def test_disk_collection_returns_usage() -> None:
    class Usage:
        total = 100
        used = 40
        free = 60

    with patch.object(system, "_mountpoints", return_value=("/",)), patch(
        "shutil.disk_usage", return_value=Usage()
    ):
        result = system.collect_disk_info()
    assert len(result) == 1
    assert result[0].percent_used == 40.0


def test_network_collection_handles_unavailable_interfaces() -> None:
    with patch.object(system.socket, "if_nameindex", side_effect=OSError):
        result = system.collect_network_info()
    assert result.hostname
    assert result.interfaces == ()


def test_network_collection_lists_interface_names_only() -> None:
    with patch.object(system.socket, "if_nameindex", return_value=[(2, "eth0"), (1, "lo")]):
        result = system.collect_network_info()
    assert result.interfaces == ("eth0", "lo")


def test_report_is_json_serializable() -> None:
    payload = system.report_to_dict(system.collect_system_report())
    encoded = json.dumps(payload)
    assert json.loads(encoded)["os"]["system"]


def test_report_to_dict_matches_dataclass_shape() -> None:
    report = system.collect_system_report()
    assert system.report_to_dict(report) == asdict(report)
