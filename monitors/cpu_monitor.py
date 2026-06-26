"""
cpu_monitor.py – Collects CPU metrics via psutil and /proc.
"""
from __future__ import annotations
import psutil
from dataclasses import dataclass, field
from utils.parser import cpu_model_name, read_loadavg, read_uptime


@dataclass
class CoreInfo:
    index: int
    percent: float
    freq_current: float   # MHz
    freq_max: float       # MHz


@dataclass
class CPUSnapshot:
    model:         str
    physical_cores: int
    logical_cores:  int
    total_percent:  float
    per_core:       list[CoreInfo]
    freq_current:   float   # MHz
    freq_max:       float   # MHz
    load_1:         float
    load_5:         float
    load_15:        float
    uptime_sec:     float
    ctx_switches:   int
    interrupts:     int
    # Rolling history (appended externally by the widget)
    history:        list[float] = field(default_factory=list)


class CPUMonitor:
    """Polls CPU data; call .snapshot() periodically."""

    MAX_HISTORY = 60  # data-points to keep

    def __init__(self) -> None:
        self._model = cpu_model_name()
        self._history: list[float] = []
        # Prime psutil so first call doesn't return 0
        psutil.cpu_percent(interval=None)
        psutil.cpu_percent(percpu=True, interval=None)

    # ------------------------------------------------------------------
    def snapshot(self) -> CPUSnapshot:
        total_pct  = psutil.cpu_percent(interval=None)
        per_pct    = psutil.cpu_percent(percpu=True, interval=None)
        freq_info  = psutil.cpu_freq(percpu=False)
        freq_per   = psutil.cpu_freq(percpu=True) or []
        stats      = psutil.cpu_stats()
        l1, l5, l15 = read_loadavg()
        uptime       = read_uptime()

        # Build per-core list
        cores: list[CoreInfo] = []
        for i, pct in enumerate(per_pct):
            if i < len(freq_per):
                fc = freq_per[i].current
                fm = freq_per[i].max or (freq_info.max if freq_info else 0)
            else:
                fc = freq_info.current if freq_info else 0
                fm = freq_info.max     if freq_info else 0
            cores.append(CoreInfo(index=i, percent=pct,
                                  freq_current=fc, freq_max=fm))

        # Rolling history
        self._history.append(total_pct)
        if len(self._history) > self.MAX_HISTORY:
            self._history = self._history[-self.MAX_HISTORY:]

        return CPUSnapshot(
            model          = self._model,
            physical_cores = psutil.cpu_count(logical=False) or 0,
            logical_cores  = psutil.cpu_count(logical=True)  or 0,
            total_percent  = total_pct,
            per_core       = cores,
            freq_current   = freq_info.current if freq_info else 0,
            freq_max       = freq_info.max     if freq_info else 0,
            load_1         = l1,
            load_5         = l5,
            load_15        = l15,
            uptime_sec     = uptime,
            ctx_switches   = stats.ctx_switches,
            interrupts     = stats.interrupts,
            history        = list(self._history),
        )
