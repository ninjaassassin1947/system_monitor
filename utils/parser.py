"""
parser.py – Low-level /proc parsers to supplement psutil.
"""
from __future__ import annotations
import os, re
from pathlib import Path


# ── /proc/cpuinfo ──────────────────────────────────────────────────────────

def read_cpuinfo() -> list[dict[str, str]]:
    """Return a list of dicts, one per logical CPU from /proc/cpuinfo."""
    processors: list[dict[str, str]] = []
    current: dict[str, str] = {}
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    if current:
                        processors.append(current)
                        current = {}
                    continue
                if ":" in line:
                    k, _, v = line.partition(":")
                    current[k.strip()] = v.strip()
        if current:
            processors.append(current)
    except OSError:
        pass
    return processors


def cpu_model_name() -> str:
    """Return the CPU model string from /proc/cpuinfo."""
    for proc in read_cpuinfo():
        name = proc.get("model name") or proc.get("Model name")
        if name:
            return name
    return "Unknown CPU"


# ── /proc/meminfo ──────────────────────────────────────────────────────────

def read_meminfo() -> dict[str, int]:
    """Return key/value pairs from /proc/meminfo (values in kB)."""
    info: dict[str, int] = {}
    try:
        with open("/proc/meminfo") as fh:
            for line in fh:
                m = re.match(r"^(\S+):\s+(\d+)", line)
                if m:
                    info[m.group(1)] = int(m.group(2))
    except OSError:
        pass
    return info


# ── /proc/stat ─────────────────────────────────────────────────────────────

def read_stat_cpu() -> list[tuple[str, list[int]]]:
    """
    Parse /proc/stat and return a list of (cpu_name, [fields]) tuples
    for every cpu* line (cpu, cpu0, cpu1 …).
    """
    result: list[tuple[str, list[int]]] = []
    try:
        with open("/proc/stat") as fh:
            for line in fh:
                if line.startswith("cpu"):
                    parts = line.split()
                    name = parts[0]
                    fields = [int(x) for x in parts[1:]]
                    result.append((name, fields))
    except OSError:
        pass
    return result


# ── /proc/net/dev ──────────────────────────────────────────────────────────

def read_net_dev() -> dict[str, dict[str, int]]:
    """Return per-interface RX/TX byte counters from /proc/net/dev."""
    ifaces: dict[str, dict[str, int]] = {}
    try:
        with open("/proc/net/dev") as fh:
            for line in fh:
                line = line.strip()
                if ":" not in line:
                    continue
                iface, _, data = line.partition(":")
                fields = data.split()
                ifaces[iface.strip()] = {
                    "rx_bytes":  int(fields[0]),
                    "tx_bytes":  int(fields[8]),
                    "rx_packets": int(fields[1]),
                    "tx_packets": int(fields[9]),
                }
    except OSError:
        pass
    return ifaces


# ── /proc/loadavg ──────────────────────────────────────────────────────────

def read_loadavg() -> tuple[float, float, float]:
    """Return (1-min, 5-min, 15-min) load averages."""
    try:
        data = Path("/proc/loadavg").read_text().split()
        return float(data[0]), float(data[1]), float(data[2])
    except (OSError, ValueError, IndexError):
        return 0.0, 0.0, 0.0


# ── /proc/uptime ───────────────────────────────────────────────────────────

def read_uptime() -> float:
    """Return system uptime in seconds."""
    try:
        data = Path("/proc/uptime").read_text().split()
        return float(data[0])
    except (OSError, ValueError):
        return 0.0
