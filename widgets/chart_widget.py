"""
chart_widget.py – Reusable live line-chart using PyQtChart.
"""
from __future__ import annotations
from PyQt6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis
from PyQt6.QtGui     import QColor, QPen, QPainter, QBrush
from PyQt6.QtCore    import Qt


class LiveChart(QChartView):
    """A minimal dark live-chart with a single animated series."""

    def __init__(
        self,
        title:      str  = "",
        max_points: int  = 60,
        y_max:      float = 100.0,
        color:      str  = "#ff1744",
        fill_color: str  = "#220010",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._max_points = max_points
        self._y_max      = y_max

        # ── Series ────────────────────────────────────────────────────
        self._series = QLineSeries()
        pen = QPen(QColor(color))
        pen.setWidth(2)
        self._series.setPen(pen)

        # Fill under the curve
        self._series.setColor(QColor(color))

        # ── Chart ─────────────────────────────────────────────────────
        chart = QChart()
        chart.addSeries(self._series)
        chart.setTitle(title)
        chart.setBackgroundBrush(QBrush(QColor("#0a0a12")))
        chart.setBackgroundRoundness(4)
        chart.setTitleBrush(QBrush(QColor("#555577")))
        chart.setTitleFont(self.font())
        chart.legend().hide()
        chart.setMargins(chart.margins().__class__(8, 4, 8, 4))

        # ── Axes ──────────────────────────────────────────────────────
        ax = QValueAxis()
        ax.setRange(0, max_points)
        ax.setVisible(False)

        ay = QValueAxis()
        ay.setRange(0, y_max)
        ay.setTickCount(3)
        ay.setLabelFormat("%.0f")
        ay.setLabelsColor(QColor("#444466"))
        ay.setGridLineColor(QColor("#141428"))
        ay.setLinePenColor(QColor("#1a1a2e"))

        chart.addAxis(ax, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(ay, Qt.AlignmentFlag.AlignLeft)
        self._series.attachAxis(ax)
        self._series.attachAxis(ay)

        self.setChart(chart)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setMinimumHeight(120)

    # ------------------------------------------------------------------
    def update_data(self, history: list[float]) -> None:
        """Replace all series data with the latest history slice."""
        self._series.clear()
        start = max(0, len(history) - self._max_points)
        for i, val in enumerate(history[start:]):
            self._series.append(i, val)


class DualLiveChart(QChartView):
    """Two-series live chart (e.g. read/write, load/mem)."""

    def __init__(
        self,
        title:       str   = "",
        label_a:     str   = "A",
        label_b:     str   = "B",
        max_points:  int   = 60,
        y_max:       float = 100.0,
        color_a:     str   = "#ff1744",
        color_b:     str   = "#ff6600",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._max_points = max_points

        def make_series(label: str, color: str) -> QLineSeries:
            s = QLineSeries()
            s.setName(label)
            pen = QPen(QColor(color))
            pen.setWidth(2)
            s.setPen(pen)
            return s

        self._sa = make_series(label_a, color_a)
        self._sb = make_series(label_b, color_b)

        chart = QChart()
        chart.addSeries(self._sa)
        chart.addSeries(self._sb)
        chart.setTitle(title)
        chart.setBackgroundBrush(QBrush(QColor("#0a0a12")))
        chart.setBackgroundRoundness(4)
        chart.setTitleBrush(QBrush(QColor("#555577")))
        chart.legend().setLabelColor(QColor("#555577"))
        chart.setMargins(chart.margins().__class__(8, 4, 8, 4))

        ax = QValueAxis(); ax.setRange(0, max_points); ax.setVisible(False)
        ay = QValueAxis()
        ay.setRange(0, y_max)
        ay.setTickCount(3)
        ay.setLabelFormat("%.0f")
        ay.setLabelsColor(QColor("#444466"))
        ay.setGridLineColor(QColor("#141428"))
        ay.setLinePenColor(QColor("#1a1a2e"))

        chart.addAxis(ax, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(ay, Qt.AlignmentFlag.AlignLeft)
        for s in (self._sa, self._sb):
            s.attachAxis(ax)
            s.attachAxis(ay)

        self.setChart(chart)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setMinimumHeight(130)

    def update_data(self, hist_a: list[float], hist_b: list[float]) -> None:
        for series, hist in ((self._sa, hist_a), (self._sb, hist_b)):
            series.clear()
            start = max(0, len(hist) - self._max_points)
            for i, val in enumerate(hist[start:]):
                series.append(i, val)
