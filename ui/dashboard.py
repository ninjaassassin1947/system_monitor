"""
dashboard.py – Overview dashboard showing all four subsystems at a glance.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QProgressBar, QFrame, QGridLayout,
)
from PyQt6.QtCore import Qt, QDateTime
from monitors.cpu_monitor    import CPUSnapshot
from monitors.memory_monitor import MemorySnapshot
from monitors.disk_monitor   import DiskSnapshot
from monitors.gpu_monitor    import GPUSnapshot
from widgets.chart_widget    import LiveChart, DualLiveChart
from utils.helpers            import fmt_bytes_str, uptime_str


def _hline():
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine); return f


class _MiniCard(QFrame):
    """A compact stat card used on the dashboard."""

    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self.setObjectName("stat_card")
        vl = QVBoxLayout(self)
        vl.setContentsMargins(14, 10, 14, 10)
        vl.setSpacing(4)

        self._lbl = QLabel(label)
        self._lbl.setObjectName("card_title")
        self._lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._val = QLabel("—")
        self._val.setObjectName("card_value")
        self._val.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setFixedHeight(6)
        self._bar.setTextVisible(False)

        self._sub = QLabel("")
        self._sub.setObjectName("card_sub")
        self._sub.setAlignment(Qt.AlignmentFlag.AlignCenter)

        for w in (self._lbl, self._val, self._bar, self._sub):
            vl.addWidget(w)

    def update(self, value: str, pct: int, sub: str = ""):
        self._val.setText(value)
        self._bar.setValue(pct)
        self._sub.setText(sub)


class DashboardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(16)

        # Title row
        title_row = QHBoxLayout()
        t = QLabel("SYSTEM OVERVIEW"); t.setObjectName("section_header")
        self._time_lbl = QLabel()
        self._time_lbl.setObjectName("card_unit")
        self._time_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        title_row.addWidget(t)
        title_row.addStretch()
        title_row.addWidget(self._time_lbl)
        root.addLayout(title_row)

        # ── 4 big stat cards ──────────────────────────────────────────
        cards_row = QHBoxLayout(); cards_row.setSpacing(14)
        self._cpu_card  = _MiniCard("CPU")
        self._ram_card  = _MiniCard("RAM")
        self._disk_card = _MiniCard("DISK")
        self._gpu_card  = _MiniCard("GPU")
        for c in (self._cpu_card, self._ram_card, self._disk_card, self._gpu_card):
            cards_row.addWidget(c)
        root.addLayout(cards_row)

        root.addWidget(_hline())

        # ── Mini charts grid ──────────────────────────────────────────
        charts_grid = QGridLayout(); charts_grid.setSpacing(12)

        cpu_chart_lbl = QLabel("CPU HISTORY"); cpu_chart_lbl.setObjectName("card_title")
        self._cpu_chart = LiveChart(max_points=60, y_max=100, color="#ff1744")
        charts_grid.addWidget(cpu_chart_lbl,  0, 0)
        charts_grid.addWidget(self._cpu_chart, 1, 0)

        ram_chart_lbl = QLabel("RAM HISTORY"); ram_chart_lbl.setObjectName("card_title")
        self._ram_chart = LiveChart(max_points=60, y_max=100, color="#cc2244")
        charts_grid.addWidget(ram_chart_lbl,  0, 1)
        charts_grid.addWidget(self._ram_chart, 1, 1)

        disk_chart_lbl = QLabel("DISK I/O (KB/s)"); disk_chart_lbl.setObjectName("card_title")
        self._disk_chart = DualLiveChart(
            label_a="R", label_b="W", y_max=10240,
            color_a="#ff1744", color_b="#ff6600"
        )
        charts_grid.addWidget(disk_chart_lbl,  2, 0)
        charts_grid.addWidget(self._disk_chart, 3, 0)

        gpu_chart_lbl = QLabel("GPU HISTORY"); gpu_chart_lbl.setObjectName("card_title")
        self._gpu_chart = LiveChart(max_points=60, y_max=100, color="#aa0033")
        charts_grid.addWidget(gpu_chart_lbl,  2, 1)
        charts_grid.addWidget(self._gpu_chart, 3, 1)

        root.addLayout(charts_grid)

        root.addWidget(_hline())

        # ── Summary info strip ────────────────────────────────────────
        info_lbl = QLabel("QUICK STATS"); info_lbl.setObjectName("card_title")
        root.addWidget(info_lbl)

        self._info_grid = QGridLayout(); self._info_grid.setSpacing(6)
        self._qs: dict[str, QLabel] = {}
        keys = ("Uptime", "Load 1m", "Load 5m", "Swap Used",
                "Disk Read", "Disk Write", "CPU Cores", "CPU Model")
        cols = 4
        for i, k in enumerate(keys):
            r, c_base = divmod(i, cols)
            kl = QLabel(k.upper()); kl.setObjectName("card_sub")
            vl = QLabel("—");       vl.setObjectName("card_unit")
            self._info_grid.addWidget(kl, r * 2,     c_base)
            self._info_grid.addWidget(vl, r * 2 + 1, c_base)
            self._qs[k] = vl
        root.addLayout(self._info_grid)
        root.addStretch()

    # ── Public refresh ────────────────────────────────────────────────
    def refresh(
        self,
        cpu:  CPUSnapshot,
        mem:  MemorySnapshot,
        disk: DiskSnapshot,
        gpu:  GPUSnapshot,
    ):
        self._time_lbl.setText(QDateTime.currentDateTime().toString("HH:mm:ss"))

        # Cards
        self._cpu_card.update(f"{cpu.total_percent:.1f}%", int(cpu.total_percent),
                               f"{cpu.freq_current:.0f} MHz")
        GB = 1024 ** 3
        self._ram_card.update(f"{mem.ram_percent:.1f}%", int(mem.ram_percent),
                               f"{mem.ram_used/GB:.1f}/{mem.ram_total/GB:.1f} GB")

        # Primary partition usage
        primary_pct = 0
        if disk.partitions:
            p = next((x for x in disk.partitions if x.mountpoint == "/"), disk.partitions[0])
            primary_pct = int(p.percent)
            self._disk_card.update(f"{p.percent:.1f}%", primary_pct,
                                    f"{fmt_bytes_str(p.used)} / {fmt_bytes_str(p.total)}")
        else:
            self._disk_card.update("—", 0)

        if gpu.available and gpu.gpus:
            g = gpu.gpus[0]
            self._gpu_card.update(f"{g.load:.1f}%", int(g.load),
                                   f"{g.temperature:.0f}°C  {g.mem_used}MB")
        else:
            self._gpu_card.update("N/A", 0, "No GPU")

        # Charts
        self._cpu_chart.update_data(cpu.history)
        self._ram_chart.update_data(mem.ram_history)
        self._disk_chart.update_data(disk.read_history, disk.write_history)
        self._gpu_chart.update_data(gpu.load_history if gpu.available else [])

        # Quick stats
        self._qs["Uptime"].setText(uptime_str(int(cpu.uptime_sec)))
        self._qs["Load 1m"].setText(f"{cpu.load_1:.2f}")
        self._qs["Load 5m"].setText(f"{cpu.load_5:.2f}")
        self._qs["Swap Used"].setText(f"{mem.swap_used/GB:.2f} GB")
        self._qs["Disk Read"].setText(f"{disk.io.read_rate/1024:.1f} KB/s")
        self._qs["Disk Write"].setText(f"{disk.io.write_rate/1024:.1f} KB/s")
        self._qs["CPU Cores"].setText(f"{cpu.physical_cores}P / {cpu.logical_cores}L")
        self._qs["CPU Model"].setText(cpu.model[:36] + ("…" if len(cpu.model) > 36 else ""))
