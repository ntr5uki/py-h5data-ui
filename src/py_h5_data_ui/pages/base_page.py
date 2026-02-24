from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QVBoxLayout, QWidget
from qfluentwidgets import BodyLabel, SubtitleLabel


class BasePage(QWidget):
    """Base page with a unified title area and content container."""

    def __init__(
        self,
        route_key: str,
        title: str,
        description: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent=parent)
        self.setObjectName(route_key)

        self._title_label = SubtitleLabel(title, self)
        self._description_label = BodyLabel(description, self)
        self._description_label.setWordWrap(True)

        self._content_container = QFrame(self)
        self._content_container.setObjectName(f"{route_key}-content")

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(24, 20, 24, 24)
        self._layout.setSpacing(12)
        self._layout.addWidget(self._title_label, 0, Qt.AlignTop)
        self._layout.addWidget(self._description_label, 0, Qt.AlignTop)
        self._layout.addWidget(self._content_container, 1)

    @property
    def content_container(self) -> QFrame:
        return self._content_container

