"""
main.py – Application entry point.
"""
import sys
import os

# Ensure the project root is on sys.path regardless of cwd
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui     import QFont, QFontDatabase
from PyQt6.QtCore    import Qt

from ui.main_window import MainWindow


def load_stylesheet(app: QApplication) -> None:
    qss_path = os.path.join(ROOT, "ui", "styles", "dark_red.qss")
    try:
        with open(qss_path) as fh:
            app.setStyleSheet(fh.read())
    except FileNotFoundError:
        print(f"[WARN] stylesheet not found: {qss_path}")


def main() -> int:
    # Hi-DPI
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("SysMonitor")
    app.setOrganizationName("SysMon")

    # Font
    font = QFont("Consolas", 10)
    if not font.exactMatch():
        font = QFont("Courier New", 10)
    app.setFont(font)

    load_stylesheet(app)

    win = MainWindow()
    win.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
