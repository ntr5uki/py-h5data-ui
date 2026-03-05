from PySide6.QtCore import Slot
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from qfluentwidgets import MSFluentWindow, NavigationItemPosition
from qfluentwidgets import FluentIcon as FIF

from py_h5_data_ui.pages import ConfigPage, HomePage, PreviewPage, ViewerPage


class MainWindow(MSFluentWindow):
    """Main application window based on MSFluentWindow."""

    def __init__(self) -> None:
        super().__init__()
        self._init_pages()
        self._connect_signals()
        self._init_navigation()
        self._init_window()

    def _init_pages(self) -> None:
        self.home_page = HomePage(self)
        self.viewer_page = ViewerPage(self)
        self.preview_page = PreviewPage(self)
        self.config_page = ConfigPage(self)

    def _connect_signals(self) -> None:
        self.viewer_page.sig_preview_requested.connect(self._open_preview_for_file)

    def _init_navigation(self) -> None:
        self.addSubInterface(self.home_page, FIF.HOME, "Home", FIF.HOME_FILL)
        self.addSubInterface(self.viewer_page, FIF.APPLICATION, "Viewer")
        self.addSubInterface(self.preview_page, FIF.VIEW, "Preview")
        self.addSubInterface(
            self.config_page,
            FIF.SETTING,
            "Config",
            position=NavigationItemPosition.BOTTOM,
        )
        self.navigationInterface.setCurrentItem(self.home_page.objectName())

    def _init_window(self) -> None:
        self.resize(900, 700)
        self.setWindowTitle("PY h5-data UI")
        self.setWindowIcon(QIcon(":/qfluentwidgets/images/logo.png"))

        screens = QApplication.screens()
        if screens:
            desktop = screens[0].availableGeometry()
            self.move(
                desktop.width() // 2 - self.width() // 2,
                desktop.height() // 2 - self.height() // 2,
            )

    @Slot(str, str, str)
    def _open_preview_for_file(
        self, file_path: str, source_path: str, source_kind: str
    ) -> None:
        self.switchTo(self.preview_page)
        self.preview_page.open_source(file_path, source_path, source_kind)
