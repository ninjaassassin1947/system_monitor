"""
memory_monitor.py – Collects RAM and Swap metrics.
"""
from __future__ import annotations
import psutil
from dataclasses import dataclass, field


@dataclass
class MemorySnapshot:
    # RAM
    ram_total:     int   # bytes
    ram_used:      int
    ram_free:      int
    ram_available: int
    ram_cached:    int
    ram_buffers:   int
    ram_percent:   float
    # Swap
    swap_total:    int
    swap_used:     int
    swap_free:     int
    swap_percent:  float
    # History
    ram_history:   list[float] = field(default_factory=list)
    swap_history:  list[float] = field(default_factory=list)


class MemoryMonitor:
    MAX_HISTORY = 60

    def __init__(self) -> None:
        self._ram_hist:  list[float] = []
        self._swap_hist: list[float] = []

    def snapshot(self) -> MemorySnapshot:
        vm   = psutil.virtual_memory()
        swap = psutil.swap_memory()

        self._ram_hist.append(vm.percent)
        self._swap_hist.append(swap.percent)
        if len(self._ram_hist)  > self.MAX_HISTORY: self._ram_hist  = self._ram_hist[-self.MAX_HISTORY:]
        if len(self._swap_hist) > self.MAX_HISTORY: self._swap_hist = self._swap_hist[-self.MAX_HISTORY:]

        return MemorySnapshot(
            ram_total     = vm.total,
            ram_used      = vm.used,
            ram_free      = vm.free,
            ram_available = vm.available,
            ram_cached    = getattr(vm, "cached",  0),
            ram_buffers   = getattr(vm, "buffers", 0),
            ram_percent   = vm.percent,
            swap_total    = swap.total,
            swap_used     = swap.used,
            swap_free     = swap.free,
            swap_percent  = swap.percent,
            ram_history   = list(self._ram_hist),
            swap_history  = list(self._swap_hist),
        )
