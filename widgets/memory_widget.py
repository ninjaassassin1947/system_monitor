"""
memory_widget.py – RAM and Swap monitoring panel.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QProgressBar, QFrame, QGridLayout,
)
from PyQt6.QtCore import Qt
from monitors.memory_monitor import MemorySnapshot
from widgets.chart_widget     import DualLiveChart
from utils.helpers             import fmt_bytes_str


def _hline():
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine); return f


class MemoryWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _stat_card(self, title, value, unit):
        frame = QFrame(); frame.setObjectName("stat_card")
        vl = QVBoxLayout(frame); vl.setContentsMargins(12, 10, 12, 10); vl.setSpacing(2)
        tl  = QLabel(title); tl.setObjectName("card_title");  tl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        val = QLabel(value); val.setObjectName("card_value"); val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ul  = QLabel(unit);  ul.setObjectName("card_unit");   ul.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for w in (tl, val, ul): vl.addWidget(w)
        return {"frame": frame, "value": val, "unit": ul}

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(14)

        t = QLabel("MEMORY MONITOR"); t.setObjectName("section_header")
        root.addWidget(t)

        # ── RAM cards ─────────────────────────────────────────────────
        ram_title = QLabel("RAM"); ram_title.setObjectName("card_title")
        root.addWidget(ram_title)

        row1 = QHBoxLayout(); row1.setSpacing(12)
        self._ram_pct   = self._stat_card("USAGE",     "0",   "%")
        self._ram_used  = self._stat_card("USED",      "0",   "GB")
        self._ram_avail = self._stat_card("AVAILABLE", "0",   "GB")
        self._ram_total = self._stat_card("TOTAL",     "0",   "GB")
        for c in (self._ram_pct, self._ram_used, self._ram_avail, self._ram_total):
            row1.addWidget(c["frame"])
        root.addLayout(row1)

        self._ram_bar = QProgressBar(); self._ram_bar.setRange(0, 100); self._ram_bar.setFixedHeight(10)
        root.addWidget(self._ram_bar)

        root.addWidget(_hline())

        # ── Swap cards ────────────────────────────────────────────────
        swap_title = QLabel("SWAP"); swap_title.setObjectName("card_title")
        root.addWidget(swap_title)

        row2 = QHBoxLayout(); row2.setSpacing(12)
        self._swap_pct  = self._stat_card("USAGE",  "0", "%")
        self._swap_used = self._stat_card("USED",   "0", "GB")
        self._swap_free = self._stat_card("FREE",   "0", "GB")
        self._swap_tot  = self._stat_card("TOTAL",  "0", "GB")
        for c in (self._swap_pct, self._swap_used, self._swap_free, self._swap_tot):
            row2.addWidget(c["frame"])
        root.addLayout(row2)

        self._swap_bar = QProgressBar(); self._swap_bar.setRange(0, 100); self._swap_bar.setFixedHeight(10)
        root.addWidget(self._swap_bar)

        root.addWidget(_hline())

        # ── Chart ─────────────────────────────────────────────────────
        chart_lbl = QLabel("RAM / SWAP HISTORY"); chart_lbl.setObjectName("card_title")
        root.addWidget(chart_lbl)
        self._chart = DualLiveChart(
            label_a="RAM", label_b="SWAP",
            y_max=100, color_a="#ff1744", color_b="#ff6600"
        )
        root.addWidget(self._chart)

        root.addWidget(_hline())

        # ── Detail grid ───────────────────────────────────────────────
        detail_lbl = QLabel("DETAILS"); detail_lbl.setObjectName("card_title")
        root.addWidget(detail_lbl)

        grid = QGridLayout(); grid.setSpacing(6)
        self._details: dict[str, QLabel] = {}
        for row, key in enumerate(("Cached", "Buffers", "Free RAM")):
            kl = QLabel(key.upper()); kl.setObjectName("card_sub")
            vl = QLabel("—");         vl.setObjectName("card_unit")
            grid.addWidget(kl, row, 0)
            grid.addWidget(vl, row, 1)
            self._details[key] = vl
        root.addLayout(grid)
        root.addStretch()

    # ── Public refresh ────────────────────────────────────────────────
    def refresh(self, snap: MemorySnapshot):
        GB = 1024 ** 3

        self._ram_pct["value"].setText(f"{snap.ram_percent:.1f}")
        self._ram_used["value"].setText(f"{snap.ram_used / GB:.2f}")
        self._ram_avail["value"].setText(f"{snap.ram_available / GB:.2f}")
        self._ram_total["value"].setText(f"{snap.ram_total / GB:.2f}")
        self._ram_bar.setValue(int(snap.ram_percent))

        self._swap_pct["value"].setText(f"{snap.swap_percent:.1f}")
        self._swap_used["value"].setText(f"{snap.swap_used / GB:.2f}")
        self._swap_free["value"].setText(f"{snap.swap_free / GB:.2f}")
        self._swap_tot["value"].setText(f"{snap.swap_total / GB:.2f}")
        self._swap_bar.setValue(int(snap.swap_percent))

        self._chart.update_data(snap.ram_history, snap.swap_history)

        self._details["Cached"].setText(fmt_bytes_str(snap.ram_cached))
        self._details["Buffers"].setText(fmt_bytes_str(snap.ram_buffers))
        self._details["Free RAM"].setText(fmt_bytes_str(snap.ram_free))
