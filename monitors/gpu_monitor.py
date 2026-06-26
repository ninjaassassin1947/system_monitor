"""
gpu_monitor.py – Collects NVIDIA GPU metrics via GPUtil (optional).
Falls back gracefully when no GPU is present or GPUtil is not installed.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class GPUInfo:
    id:            int
    name:          str
    load:          float   # 0-100
    mem_used:      int     # MB
    mem_total:     int     # MB
    mem_percent:   float
    temperature:   float   # °C
    driver:        str


@dataclass
class GPUSnapshot:
    gpus:          list[GPUInfo]
    available:     bool
    error:         str
    load_history:  list[float] = field(default_factory=list)
    mem_history:   list[float] = field(default_factory=list)


class GPUMonitor:
    MAX_HISTORY = 60

    def __init__(self) -> None:
        self._gputil  = None
        self._load_hist: list[float] = []
        self._mem_hist:  list[float] = []
        try:
            import GPUtil
            self._gputil = GPUtil
        except ImportError:
            pass

    def snapshot(self) -> GPUSnapshot:
        if self._gputil is None:
            return GPUSnapshot(gpus=[], available=False,
                               error="GPUtil not installed  (pip install gputil)")

        try:
            raw = self._gputil.getGPUs()
        except Exception as exc:
            return GPUSnapshot(gpus=[], available=False, error=str(exc))

        if not raw:
            return GPUSnapshot(gpus=[], available=False,
                               error="No NVIDIA GPU detected")

        gpus: list[GPUInfo] = []
        for g in raw:
            mem_pct = (g.memoryUsed / g.memoryTotal * 100) if g.memoryTotal else 0
            gpus.append(GPUInfo(
                id          = g.id,
                name        = g.name,
                load        = g.load * 100,
                mem_used    = int(g.memoryUsed),
                mem_total   = int(g.memoryTotal),
                mem_percent = mem_pct,
                temperature = g.temperature,
                driver      = g.driver,
            ))

        # Track the primary GPU
        primary = gpus[0]
        self._load_hist.append(primary.load)
        self._mem_hist.append(primary.mem_percent)
        if len(self._load_hist) > self.MAX_HISTORY: self._load_hist = self._load_hist[-self.MAX_HISTORY:]
        if len(self._mem_hist)  > self.MAX_HISTORY: self._mem_hist  = self._mem_hist[-self.MAX_HISTORY:]

        return GPUSnapshot(
            gpus         = gpus,
            available    = True,
            error        = "",
            load_history = list(self._load_hist),
            mem_history  = list(self._mem_hist),
        )
