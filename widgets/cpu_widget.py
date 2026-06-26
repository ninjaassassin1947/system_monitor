"""
cpu_widget.py – CPU monitoring panel.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QProgressBar, QGridLayout, QFrame, QScrollArea,
)
from PyQt6.QtCore import Qt
from monitors.cpu_monitor import CPUSnapshot
from widgets.chart_widget  import LiveChart
from utils.helpers          import fmt_freq, uptime_str


def _hline() -> QFrame:
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine); return f


class CPUWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    # ── Layout ────────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(14)

        # Title
        t = QLabel("CPU MONITOR"); t.setObjectName("section_header")
        root.addWidget(t)

        # ── Top stat row ──────────────────────────────────────────────
        top = QHBoxLayout(); top.setSpacing(12)
        self._total_pct  = self._stat_card("UTILISATION",  "0",  "%")
        self._freq_card  = self._stat_card("FREQUENCY",    "0",  "MHz")
        self._cores_card = self._stat_card("CORES",        "0",  "L")
        self._load_card  = self._stat_card("LOAD  1m",     "0.0","")
        for c in (self._total_pct, self._freq_card, self._cores_card, self._load_card):
            top.addWidget(c["frame"])
        root.addLayout(top)

        # Model label
        self._model_lbl = QLabel("—")
        self._model_lbl.setObjectName("card_sub")
        self._model_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._model_lbl)

        root.addWidget(_hline())

        # ── Chart ─────────────────────────────────────────────────────
        chart_lbl = QLabel("CPU USAGE HISTORY"); chart_lbl.setObjectName("card_title")
        root.addWidget(chart_lbl)
        self._chart = LiveChart(max_points=60, y_max=100)
        root.addWidget(self._chart)

        root.addWidget(_hline())

        # ── Per-core bars ─────────────────────────────────────────────
        pc_lbl = QLabel("PER CORE"); pc_lbl.setObjectName("card_title")
        root.addWidget(pc_lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(220)
        inner = QWidget(); inner.setObjectName("inner_scroll")
        self._core_layout = QGridLayout(inner)
        self._core_layout.setContentsMargins(4, 4, 4, 4)
        self._core_layout.setSpacing(6)
        scroll.setWidget(inner)
        root.addWidget(scroll)

        root.addWidget(_hline())

        # ── Info grid ─────────────────────────────────────────────────
        info_lbl = QLabel("SYSTEM INFO"); info_lbl.setObjectName("card_title")
        root.addWidget(info_lbl)
        grid = QGridLayout(); grid.setSpacing(6)
        self._info_labels: dict[str, QLabel] = {}
        for row, key in enumerate(("Uptime", "Load 5m", "Load 15m",
                                   "Ctx Switches", "Interrupts")):
            kl = QLabel(key.upper()); kl.setObjectName("card_sub")
            vl = QLabel("—");         vl.setObjectName("card_unit")
            grid.addWidget(kl, row, 0)
            grid.addWidget(vl, row, 1)
            self._info_labels[key] = vl
        root.addLayout(grid)

        root.addStretch()
        self._core_bars: list[tuple[QLabel, QProgressBar, QLabel]] = []

    # ── Helpers ───────────────────────────────────────────────────────
    def _stat_card(self, title: str, value: str, unit: str) -> dict:
        frame = QFrame(); frame.setObjectName("stat_card")
        vl = QVBoxLayout(frame); vl.setContentsMargins(12, 10, 12, 10); vl.setSpacing(2)
        tl = QLabel(title); tl.setObjectName("card_title"); tl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        val = QLabel(value); val.setObjectName("card_value"); val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ul  = QLabel(unit);  ul.setObjectName("card_unit");  ul.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for w in (tl, val, ul): vl.addWidget(w)
        return {"frame": frame, "title": tl, "value": val, "unit": ul}

    def _ensure_core_bars(self, n: int):
        while len(self._core_bars) < n:
            idx = len(self._core_bars)
            row = idx // 2; col_base = (idx % 2) * 3
            lbl = QLabel(f"C{idx}"); lbl.setObjectName("card_sub"); lbl.setFixedWidth(28)
            bar = QProgressBar(); bar.setRange(0, 100); bar.setFixedHeight(8)
            pct = QLabel("0%"); pct.setObjectName("card_unit"); pct.setFixedWidth(36)
            self._core_layout.addWidget(lbl, row, col_base)
            self._core_layout.addWidget(bar, row, col_base + 1)
            self._core_layout.addWidget(pct, row, col_base + 2)
            self._core_bars.append((lbl, bar, pct))

    # ── Public refresh ────────────────────────────────────────────────
    def refresh(self, snap: CPUSnapshot):
        self._total_pct["value"].setText(f"{snap.total_percent:.1f}")
        self._freq_card["value"].setText(f"{snap.freq_current:.0f}")
        self._freq_card["unit"].setText("MHz")
        self._cores_card["value"].setText(str(snap.logical_cores))
        self._cores_card["unit"].setText(f"/ {snap.physical_cores}P")
        self._load_card["value"].setText(f"{snap.load_1:.2f}")
        self._model_lbl.setText(snap.model)

        self._chart.update_data(snap.history)

        self._ensure_core_bars(len(snap.per_core))
        for i, core in enumerate(snap.per_core):
            lbl, bar, pct = self._core_bars[i]
            bar.setValue(int(core.percent))
            pct.setText(f"{core.percent:.0f}%")

        self._info_labels["Uptime"].setText(uptime_str(int(snap.uptime_sec)))
        self._info_labels["Load 5m"].setText(f"{snap.load_5:.2f}")
        self._info_labels["Load 15m"].setText(f"{snap.load_15:.2f}")
        self._info_labels["Ctx Switches"].setText(f"{snap.ctx_switches:,}")
        self._info_labels["Interrupts"].setText(f"{snap.interrupts:,}")
