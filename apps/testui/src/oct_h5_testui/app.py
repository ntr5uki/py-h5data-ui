import sys

from PySide6.QtWidgets import QApplication

from oct_h5_ctrlui import MainWindow


def run() -> int:
    """Application entry point."""
    app = QApplication.instance()
    owns_app = app is None
    if app is None:
        app = QApplication(sys.argv)

    app.setApplicationName("PY h5 数据界面")

    window = MainWindow()
    window.show()

    if owns_app:
        return app.exec()
    return 0


def main() -> int:
    return run()
