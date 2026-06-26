"""
helpers.py – Formatting and colour utilities.
"""
from __future__ import annotations


def fmt_bytes(n: int, decimals: int = 1) -> tuple[float, str]:
    """Return (value, unit) with an appropriate binary prefix."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return round(n, decimals), unit
        n /= 1024
    return round(n, decimals), "PB"


def fmt_bytes_str(n: int) -> str:
    val, unit = fmt_bytes(n)
    return f"{val} {unit}"


def fmt_freq(hz: float) -> str:
    """Format a frequency in Hz to a human-readable string."""
    if hz >= 1_000:
        return f"{hz / 1_000:.2f} GHz"
    return f"{hz:.0f} MHz"


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def pct_color(pct: float) -> str:
    """Return a CSS / QSS hex colour for a percentage value."""
    if pct < 60:
        return "#ff1744"
    if pct < 85:
        return "#ff6600"
    return "#ff0000"


def uptime_str(seconds: int) -> str:
    d, rem = divmod(int(seconds), 86400)
    h, rem = divmod(rem, 3600)
    m, s   = divmod(rem, 60)
    parts = []
    if d:
        parts.append(f"{d}d")
    if h or d:
        parts.append(f"{h:02d}h")
    parts.append(f"{m:02d}m")
    parts.append(f"{s:02d}s")
    return " ".join(parts)
