"""
gpu_widget.py – GPU monitoring panel.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QProgressBar, QFrame, QGridLayout,
)
from PyQt6.QtCore import Qt
from monitors.gpu_monitor import GPUSnapshot, GPUInfo
from widgets.chart_widget  import DualLiveChart


def _hline():
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine); return f


class GPUWidget(QWidget):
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

        t = QLabel("GPU MONITOR"); t.setObjectName("section_header")
        root.addWidget(t)

        self._no_gpu_lbl = QLabel()
        self._no_gpu_lbl.setObjectName("card_sub")
        self._no_gpu_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._no_gpu_lbl)

        self._gpu_name = QLabel("—")
        self._gpu_name.setObjectName("card_unit")
        self._gpu_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._gpu_name)

        # Stat cards
        row = QHBoxLayout(); row.setSpacing(12)
        self._load_card = self._stat_card("GPU LOAD",  "0", "%")
        self._mem_card  = self._stat_card("MEM USED",  "0", "MB")
        self._temp_card = self._stat_card("TEMP",      "0", "°C")
        self._memP_card = self._stat_card("MEM USAGE", "0", "%")
        for c in (self._load_card, self._mem_card, self._temp_card, self._memP_card):
            row.addWidget(c["frame"])
        root.addLayout(row)

        self._load_bar = QProgressBar(); self._load_bar.setRange(0, 100); self._load_bar.setFixedHeight(10)
        self._mem_bar  = QProgressBar(); self._mem_bar.setRange(0, 100);  self._mem_bar.setFixedHeight(10)
        root.addWidget(self._load_bar)
        root.addWidget(self._mem_bar)

        root.addWidget(_hline())

        chart_lbl = QLabel("LOAD / MEMORY HISTORY"); chart_lbl.setObjectName("card_title")
        root.addWidget(chart_lbl)
        self._chart = DualLiveChart(
            label_a="LOAD", label_b="MEM %",
            y_max=100, color_a="#ff1744", color_b="#cc3300"
        )
        root.addWidget(self._chart)

        root.addWidget(_hline())

        # Driver info
        info_lbl = QLabel("GPU INFO"); info_lbl.setObjectName("card_title")
        root.addWidget(info_lbl)
        grid = QGridLayout(); grid.setSpacing(6)
        self._info: dict[str, QLabel] = {}
        for i, key in enumerate(("Driver", "Mem Total")):
            kl = QLabel(key.upper()); kl.setObjectName("card_sub")
            vl = QLabel("—");         vl.setObjectName("card_unit")
            grid.addWidget(kl, i, 0)
            grid.addWidget(vl, i, 1)
            self._info[key] = vl
        root.addLayout(grid)
        root.addStretch()

    def refresh(self, snap: GPUSnapshot):
        if not snap.available:
            self._no_gpu_lbl.setText(snap.error)
            self._gpu_name.setText("NO GPU AVAILABLE")
            return

        self._no_gpu_lbl.setText("")
        g: GPUInfo = snap.gpus[0]

        self._gpu_name.setText(g.name)
        self._load_card["value"].setText(f"{g.load:.1f}")
        self._mem_card["value"].setText(str(g.mem_used))
        self._temp_card["value"].setText(f"{g.temperature:.0f}")
        self._memP_card["value"].setText(f"{g.mem_percent:.1f}")

        self._load_bar.setValue(int(g.load))
        self._mem_bar.setValue(int(g.mem_percent))

        self._chart.update_data(snap.load_history, snap.mem_history)

        self._info["Driver"].setText(g.driver)
        self._info["Mem Total"].setText(f"{g.mem_total} MB")
