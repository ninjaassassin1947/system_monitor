"""
disk_widget.py – Disk / storage monitoring panel.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QProgressBar, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView,
)
from PyQt6.QtCore import Qt
from monitors.disk_monitor import DiskSnapshot
from widgets.chart_widget   import DualLiveChart
from utils.helpers           import fmt_bytes_str


def _hline():
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine); return f


class DiskWidget(QWidget):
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

        t = QLabel("STORAGE MONITOR"); t.setObjectName("section_header")
        root.addWidget(t)

        # I/O stat cards
        io_lbl = QLabel("DISK I/O"); io_lbl.setObjectName("card_title")
        root.addWidget(io_lbl)

        row = QHBoxLayout(); row.setSpacing(12)
        self._read_rate  = self._stat_card("READ RATE",  "0", "KB/s")
        self._write_rate = self._stat_card("WRITE RATE", "0", "KB/s")
        self._read_tot   = self._stat_card("TOTAL READ",  "0", "GB")
        self._write_tot  = self._stat_card("TOTAL WRITE", "0", "GB")
        for c in (self._read_rate, self._write_rate, self._read_tot, self._write_tot):
            row.addWidget(c["frame"])
        root.addLayout(row)

        root.addWidget(_hline())

        # Chart
        chart_lbl = QLabel("READ / WRITE HISTORY (KB/s)"); chart_lbl.setObjectName("card_title")
        root.addWidget(chart_lbl)
        self._chart = DualLiveChart(
            label_a="READ", label_b="WRITE",
            y_max=10240,  # 10 MB/s default scale
            color_a="#ff1744", color_b="#ff6600"
        )
        root.addWidget(self._chart)

        root.addWidget(_hline())

        # Partition table
        parts_lbl = QLabel("PARTITIONS"); parts_lbl.setObjectName("card_title")
        root.addWidget(parts_lbl)

        self._table = QTableWidget(0, 6)
        self._table.setHorizontalHeaderLabels(
            ["DEVICE", "MOUNT", "FS", "TOTAL", "USED", "FREE"]
        )
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setMaximumHeight(200)
        root.addWidget(self._table)

        root.addStretch()

    def _cell(self, text: str) -> QTableWidgetItem:
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        return item

    def refresh(self, snap: DiskSnapshot):
        io = snap.io
        rr = io.read_rate  / 1024        # KB/s
        wr = io.write_rate / 1024
        GB = 1024 ** 3

        # Adaptive unit for rates
        if rr >= 1024:
            self._read_rate["value"].setText(f"{rr/1024:.2f}")
            self._read_rate["unit"].setText("MB/s")
        else:
            self._read_rate["value"].setText(f"{rr:.1f}")
            self._read_rate["unit"].setText("KB/s")

        if wr >= 1024:
            self._write_rate["value"].setText(f"{wr/1024:.2f}")
            self._write_rate["unit"].setText("MB/s")
        else:
            self._write_rate["value"].setText(f"{wr:.1f}")
            self._write_rate["unit"].setText("KB/s")

        self._read_tot["value"].setText(f"{io.read_bytes / GB:.2f}")
        self._write_tot["value"].setText(f"{io.write_bytes / GB:.2f}")

        self._chart.update_data(snap.read_history, snap.write_history)

        # Partition table
        self._table.setRowCount(len(snap.partitions))
        for r, p in enumerate(snap.partitions):
            self._table.setItem(r, 0, self._cell(p.device))
            self._table.setItem(r, 1, self._cell(p.mountpoint))
            self._table.setItem(r, 2, self._cell(p.fstype))
            self._table.setItem(r, 3, self._cell(fmt_bytes_str(p.total)))
            self._table.setItem(r, 4, self._cell(fmt_bytes_str(p.used)))
            self._table.setItem(r, 5, self._cell(fmt_bytes_str(p.free)))
