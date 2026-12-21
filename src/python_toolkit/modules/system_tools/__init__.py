"""Read-only system diagnostics."""

from python_toolkit.modules.system_tools.system import (
    collect_disk_info,
    collect_memory_info,
    collect_network_info,
    collect_system_report,
    report_to_dict,
)

__all__ = [
    "collect_disk_info",
    "collect_memory_info",
    "collect_network_info",
    "collect_system_report",
    "report_to_dict",
]
