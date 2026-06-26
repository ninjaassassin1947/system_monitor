"""
main_window.py – Application shell: sidebar navigation + content stack.
"""
from __future__ import annotations
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QStackedWidget, QPushButton, QFrame, QSizePolicy,
)
from PyQt6.QtCore  import Qt, QTimer, QDateTime, pyqtSlot
from PyQt6.QtGui   import QFont

from monitors.cpu_monitor    import CPUMonitor
from monitors.memory_monitor import MemoryMonitor
from monitors.disk_monitor   import DiskMonitor
from monitors.gpu_monitor    import GPUMonitor

from ui.dashboard       import DashboardWidget
from widgets.cpu_widget  import CPUWidget
from widgets.memory_widget import MemoryWidget
from widgets.gpu_widget  import GPUWidget
from widgets.disk_widget import DiskWidget


NAV_ITEMS = [
    ("OVERVIEW",  "◈"),
    ("CPU",       "▣"),
    ("MEMORY",    "▤"),
    ("STORAGE",   "▥"),
    ("GPU",       "▦"),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SYS MONITOR")
        self.resize(1200, 780)
        self.setMinimumSize(900, 600)

        # ── Monitors ──────────────────────────────────────────────────
        self._cpu_mon  = CPUMonitor()
        self._mem_mon  = MemoryMonitor()
        self._disk_mon = DiskMonitor()
        self._gpu_mon  = GPUMonitor()

        # Initial snapshots
        self._cpu_snap  = self._cpu_mon.snapshot()
        self._mem_snap  = self._mem_mon.snapshot()
        self._disk_snap = self._disk_mon.snapshot()
        self._gpu_snap  = self._gpu_mon.snapshot()

        # ── Build UI ──────────────────────────────────────────────────
        central = QWidget()
        self.setCentralWidget(central)
        root_h = QHBoxLayout(central)
        root_h.setContentsMargins(0, 0, 0, 0)
        root_h.setSpacing(0)

        root_h.addWidget(self._build_sidebar())

        # Right side: header + stacked content
        right = QWidget()
        right_v = QVBoxLayout(right)
        right_v.setContentsMargins(0, 0, 0, 0)
        right_v.setSpacing(0)
        right_v.addWidget(self._build_header())
        right_v.addWidget(self._build_stack())
        root_h.addWidget(right)

        # ── Timer ─────────────────────────────────────────────────────
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)   # 1 second refresh

        # ── Clock timer ───────────────────────────────────────────────
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(500)

        self._nav_switch(0)   # start on overview

    # ── Sidebar ───────────────────────────────────────────────────────
    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget(); sidebar.setObjectName("sidebar")
        vl = QVBoxLayout(sidebar); vl.setContentsMargins(0, 0, 0, 0); vl.setSpacing(0)

        # Brand block
        brand = QWidget(); brand.setFixedHeight(90)
        bl = QVBoxLayout(brand); bl.setContentsMargins(20, 18, 20, 14); bl.setSpacing(2)
        lbl1 = QLabel("SYS"); lbl1.setObjectName("brand_label")
        lbl2 = QLabel("MON"); lbl2.setObjectName("brand_label")
        lbl3 = QLabel("MONITOR"); lbl3.setObjectName("brand_sub")
        lbl3.setAlignment(Qt.AlignmentFlag.AlignLeft)
        for w in (lbl1, lbl2, lbl3): bl.addWidget(w)
        vl.addWidget(brand)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine); vl.addWidget(sep)

        # Nav buttons
        self._nav_btns: list[QPushButton] = []
        for idx, (label, icon) in enumerate(NAV_ITEMS):
            btn = QPushButton(f"  {icon}  {label}")
            btn.setObjectName("nav_button")
            btn.setCheckable(False)
            btn.setProperty("active", "false")
            btn.clicked.connect(lambda checked, i=idx: self._nav_switch(i))
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setFixedHeight(46)
            vl.addWidget(btn)
            self._nav_btns.append(btn)

        vl.addStretch()

        # Bottom version tag
        ver_lbl = QLabel("v1.0.0  //  LINUX")
        ver_lbl.setObjectName("brand_sub")
        ver_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver_lbl.setContentsMargins(0, 0, 0, 16)
        vl.addWidget(ver_lbl)

        return sidebar

    # ── Header ────────────────────────────────────────────────────────
    def _build_header(self) -> QWidget:
        header = QWidget(); header.setObjectName("header_bar")
        hl = QHBoxLayout(header); hl.setContentsMargins(24, 0, 24, 0)

        self._page_title = QLabel("OVERVIEW")
        self._page_title.setObjectName("header_title")
        hl.addWidget(self._page_title)
        hl.addStretch()

        # Clock
        clock_col = QVBoxLayout(); clock_col.setSpacing(0)
        self._clock_lbl = QLabel()
        self._clock_lbl.setObjectName("clock_label")
        self._clock_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        self._date_lbl = QLabel()
        self._date_lbl.setObjectName("date_label")
        self._date_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        clock_col.addWidget(self._clock_lbl)
        clock_col.addWidget(self._date_lbl)
        hl.addLayout(clock_col)

        return header

    # ── Stacked pages ─────────────────────────────────────────────────
    def _build_stack(self) -> QStackedWidget:
        from PyQt6.QtWidgets import QScrollArea

        self._stack = QStackedWidget()

        pages = [
            DashboardWidget(),
            CPUWidget(),
            MemoryWidget(),
            DiskWidget(),
            GPUWidget(),
        ]
        self._pages = pages

        for page in pages:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(page)
            self._stack.addWidget(scroll)

        return self._stack

    # ── Navigation ────────────────────────────────────────────────────
    def _nav_switch(self, idx: int):
        for i, btn in enumerate(self._nav_btns):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        self._stack.setCurrentIndex(idx)
        self._page_title.setText(NAV_ITEMS[idx][0])

    # ── Tick ──────────────────────────────────────────────────────────
    @pyqtSlot()
    def _tick(self):
        self._cpu_snap  = self._cpu_mon.snapshot()
        self._mem_snap  = self._mem_mon.snapshot()
        self._disk_snap = self._disk_mon.snapshot()
        self._gpu_snap  = self._gpu_mon.snapshot()

        idx = self._stack.currentIndex()
        page = self._pages[idx]

        if idx == 0:
            page.refresh(self._cpu_snap, self._mem_snap,
                         self._disk_snap, self._gpu_snap)
        elif idx == 1:
            page.refresh(self._cpu_snap)
        elif idx == 2:
            page.refresh(self._mem_snap)
        elif idx == 3:
            page.refresh(self._disk_snap)
        elif idx == 4:
            page.refresh(self._gpu_snap)

    @pyqtSlot()
    def _update_clock(self):
        now = QDateTime.currentDateTime()
        self._clock_lbl.setText(now.toString("HH:mm:ss"))
        self._date_lbl.setText(now.toString("ddd, dd MMM yyyy").upper())
