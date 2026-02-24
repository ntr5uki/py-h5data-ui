import sys

from PySide6.QtWidgets import QApplication

from py_h5_data_ui.main_window import MainWindow


def run() -> int:
    """Application entry point."""
    app = QApplication.instance()
    owns_app = app is None
    if app is None:
        app = QApplication(sys.argv)

    app.setApplicationName("PY h5-data UI")

    window = MainWindow()
    window.show()

    if owns_app:
        return app.exec()
    return 0

