"""HYDRA NEXUS - Security tool inventory manager."""

import shutil
import subprocess
from dataclasses import asdict, dataclass


@dataclass
class ToolInfo:
    name: str
    executable: str
    installed: bool
    version: str = ""
    status: str = "NOT FOUND"


class ToolManager:
    """Detect installed tools and read their version information."""

    TOOLS = {
        "Hydra": ("hydra", ["-h"]),
        "John": ("john", ["--list=build-info"]),
        "Nmap": ("nmap", ["--version"]),
        "SQLmap": ("sqlmap", ["--version"]),
        "Nikto": ("nikto", ["-Version"]),
        "Gobuster": ("gobuster", ["--help"]),
    }

    @classmethod
    def check_tool(cls, name):
        if name not in cls.TOOLS:
            raise ValueError(f"Unsupported tool: {name}")

        executable, arguments = cls.TOOLS[name]
        path = shutil.which(executable)

        if not path:
            return ToolInfo(name, executable, False)

        try:
            result = subprocess.run(
                [path, *arguments],
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            output = (result.stdout + "\n" + result.stderr).strip()
            first_line = next(
                (line.strip() for line in output.splitlines() if line.strip()),
                "Version information unavailable",
            )
            return ToolInfo(
                name=name,
                executable=path,
                installed=True,
                version=first_line[:180],
                status="INSTALLED",
            )
        except (subprocess.TimeoutExpired, OSError) as error:
            return ToolInfo(
                name, path, True,
                version=str(error)[:180],
                status="DETECTED - CHECK FAILED",
            )

    @classmethod
    def inventory(cls):
        return [
            asdict(cls.check_tool(name))
            for name in cls.TOOLS
        ]

    @classmethod
    def summary(cls):
        tools = cls.inventory()
        installed = sum(item["installed"] for item in tools)
        return {
            "total": len(tools),
            "installed": installed,
            "missing": len(tools) - installed,
            "tools": tools,
        }
