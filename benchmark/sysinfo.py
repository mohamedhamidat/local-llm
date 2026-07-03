"""Collect the current machine + Ollama environment at run time.

Detected fresh on every run so the report always reflects the hardware the
benchmark actually ran on — if you swap machines, the numbers stay honest.
Best-effort and cross-platform: every field falls back to "unknown" rather
than raising.
"""

from __future__ import annotations

import json
import platform
import subprocess
import urllib.error
import urllib.request


def _sh(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout.strip()
    except (subprocess.SubprocessError, OSError):
        return ""


def _bytes_to_gb(raw: str) -> str:
    try:
        return f"{int(raw) / 1024**3:.0f} GB"
    except (ValueError, TypeError):
        return "unknown"


def ollama_version(host: str = "http://localhost:11434") -> str:
    try:
        with urllib.request.urlopen(f"{host}/api/version", timeout=5) as resp:
            return json.load(resp).get("version", "unknown")
    except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError):
        return _sh(["ollama", "--version"]).replace("ollama version is ", "") or "unknown"


def collect(host: str = "http://localhost:11434") -> dict[str, str]:
    system = platform.system()
    info: dict[str, str] = {
        "os": f"{system} {platform.release()}",
        "arch": platform.machine(),
        "python": platform.python_version(),
        "ollama": ollama_version(host),
        "chip": "unknown",
        "cpu_cores": str(_sh(["getconf", "_NPROCESSORS_ONLN"]) or "unknown"),
        "memory": "unknown",
    }

    if system == "Darwin":
        info["chip"] = _sh(["sysctl", "-n", "machdep.cpu.brand_string"]) or "unknown"
        info["cpu_cores"] = _sh(["sysctl", "-n", "hw.ncpu"]) or info["cpu_cores"]
        info["memory"] = _bytes_to_gb(_sh(["sysctl", "-n", "hw.memsize"]))
        ver = platform.mac_ver()[0]
        if ver:
            info["os"] = f"macOS {ver} ({platform.machine()})"
    elif system == "Linux":
        # /proc/cpuinfo model name, /proc/meminfo MemTotal
        try:
            with open("/proc/cpuinfo") as f:
                for line in f:
                    if line.startswith("model name"):
                        info["chip"] = line.split(":", 1)[1].strip()
                        break
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemTotal"):
                        kb = int(line.split()[1])
                        info["memory"] = f"{kb / 1024**2:.0f} GB"
                        break
        except OSError:
            pass
    elif system == "Windows":
        info["chip"] = _sh(["wmic", "cpu", "get", "name"]).splitlines()[-1].strip() or "unknown"

    return info


if __name__ == "__main__":
    for k, v in collect().items():
        print(f"{k:12} {v}")
