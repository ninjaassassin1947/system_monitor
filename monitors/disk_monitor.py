"""
disk_monitor.py – Collects disk / storage metrics.
"""
from __future__ import annotations
import psutil
from dataclasses import dataclass, field


@dataclass
class PartitionInfo:
    device:     str
    mountpoint: str
    fstype:     str
    total:      int
    used:       int
    free:       int
    percent:    float


@dataclass
class DiskIOInfo:
    read_bytes:  int
    write_bytes: int
    read_count:  int
    write_count: int
    read_rate:   float   # bytes/s (computed)
    write_rate:  float


@dataclass
class DiskSnapshot:
    partitions:    list[PartitionInfo]
    io:            DiskIOInfo
    read_history:  list[float] = field(default_factory=list)
    write_history: list[float] = field(default_factory=list)


class DiskMonitor:
    MAX_HISTORY = 60

    def __init__(self) -> None:
        self._prev_io     = psutil.disk_io_counters()
        self._read_hist:  list[float] = []
        self._write_hist: list[float] = []

    def snapshot(self) -> DiskSnapshot:
        # Partitions
        parts: list[PartitionInfo] = []
        for p in psutil.disk_partitions(all=False):
            try:
                u = psutil.disk_usage(p.mountpoint)
                parts.append(PartitionInfo(
                    device     = p.device,
                    mountpoint = p.mountpoint,
                    fstype     = p.fstype,
                    total      = u.total,
                    used       = u.used,
                    free       = u.free,
                    percent    = u.percent,
                ))
            except PermissionError:
                pass

        # IO
        curr = psutil.disk_io_counters()
        read_rate  = 0.0
        write_rate = 0.0
        if self._prev_io and curr:
            read_rate  = max(0, curr.read_bytes  - self._prev_io.read_bytes)
            write_rate = max(0, curr.write_bytes - self._prev_io.write_bytes)
        self._prev_io = curr

        io = DiskIOInfo(
            read_bytes  = curr.read_bytes  if curr else 0,
            write_bytes = curr.write_bytes if curr else 0,
            read_count  = curr.read_count  if curr else 0,
            write_count = curr.write_count if curr else 0,
            read_rate   = read_rate,
            write_rate  = write_rate,
        )

        self._read_hist.append(read_rate  / 1024)  # KB/s
        self._write_hist.append(write_rate / 1024)
        if len(self._read_hist)  > self.MAX_HISTORY: self._read_hist  = self._read_hist[-self.MAX_HISTORY:]
        if len(self._write_hist) > self.MAX_HISTORY: self._write_hist = self._write_hist[-self.MAX_HISTORY:]

        return DiskSnapshot(
            partitions    = parts,
            io            = io,
            read_history  = list(self._read_hist),
            write_history = list(self._write_hist),
        )
