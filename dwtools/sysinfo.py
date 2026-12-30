"""System information — works on Linux, Termux (Android), macOS, Windows."""
import os
import platform
import shutil
import socket
import sys
import time


def _memory() -> dict:
    info = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                key, _, rest = line.partition(":")
                if key in ("MemTotal", "MemAvailable"):
                    info[key] = int(rest.split()[0]) * 1024  # kB -> bytes
    except OSError:
        pass
    return info


def _gb(num_bytes) -> str:
    return f"{num_bytes / 1024 ** 3:.2f} GB" if num_bytes else "unknown"


def collect() -> dict:
    disk = shutil.disk_usage(os.path.expanduser("~"))
    mem = _memory()
    return {
        "hostname": socket.gethostname(),
        "os": f"{platform.system()} {platform.release()}",
        "machine": platform.machine(),
        "processor": platform.processor() or "unknown",
        "cpu_cores": os.cpu_count(),
        "python": sys.version.split()[0],
        "ram_total": _gb(mem.get("MemTotal")),
        "ram_available": _gb(mem.get("MemAvailable")),
        "disk_total": _gb(disk.total),
        "disk_free": _gb(disk.free),
        "home": os.path.expanduser("~"),
        "time": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "termux": "com.termux" in os.environ.get("PREFIX", ""),
    }


def format_info(info: dict = None) -> str:
    info = info or collect()
    lines = [
        f"Hostname   : {info['hostname']}",
        f"OS         : {info['os']} ({info['machine']})",
        f"Processor  : {info['processor']}",
        f"CPU cores  : {info['cpu_cores']}",
        f"Python     : {info['python']}",
        f"RAM        : {info['ram_available']} free / {info['ram_total']} total",
        f"Disk (home): {info['disk_free']} free / {info['disk_total']} total",
        f"Home       : {info['home']}",
        f"Termux     : {'yes' if info['termux'] else 'no'}",
        f"Time       : {info['time']}",
    ]
    return "\n".join(lines)
