"""Read-only system and security-tool inventory."""

import platform
import sys

from core.tool_manager import ToolManager


def run_system_audit():
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "machine": platform.machine(),
        "python": sys.version.split()[0],
        "tool_inventory": ToolManager.summary(),
    }
