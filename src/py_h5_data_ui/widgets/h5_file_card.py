from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QPoint, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout
from qfluentwidgets import (
    Action,
    BodyLabel,
    CaptionLabel,
    CardWidget,
    FluentIcon as FIF,
    IconWidget,
    RoundMenu,
    StrongBodyLabel,
    TransparentPushButton,
    TransparentToolButton,
)


class H5FileCard(CardWidget):
    """Card component for one H5 file."""

    sig_open_h5 = Signal(str)

    def __init__(
        self,
        file_path: str | Path,
        thumbnail: QPixmap,
        mode_name: str = "Unknown mode",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.file_path = Path(file_path)
        self.mode_name = mode_name
        self._build_ui(thumbnail)

    def _build_ui(self, thumbnail: QPixmap) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        thumb_widget = IconWidget(QIcon(thumbnail))
        thumb_widget.setFixedSize(80, 80)
        layout.addWidget(thumb_widget)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        name_label = StrongBodyLabel(self.file_path.name)
        path_label = CaptionLabel(str(self.file_path))
        path_label.setWordWrap(True)
        mode_label = CaptionLabel(f"Mode: {self.mode_name}")
        time_label = CaptionLabel(f"Modified: {self._modified_time_text()}")

        info_layout.addWidget(name_label)
        info_layout.addWidget(path_label)
        info_layout.addWidget(mode_label)
        info_layout.addWidget(time_label)

        layout.addLayout(info_layout, 1)

        open_button = TransparentPushButton(FIF.VIEW, "Open")
        open_button.clicked.connect(self._emit_open)
        layout.addWidget(open_button)

        more_button = TransparentToolButton(FIF.MORE)
        more_button.clicked.connect(self._show_menu)
        layout.addWidget(more_button)
        self._more_button = more_button

    def _modified_time_text(self) -> str:
        try:
            ts = self.file_path.stat().st_mtime
        except OSError:
            return "-"
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")

    def _emit_open(self) -> None:
        self.sig_open_h5.emit(str(self.file_path))

    def _show_menu(self) -> None:
        menu = RoundMenu(parent=self)
        open_action = Action(FIF.VIEW, "Open", self)
        open_action.triggered.connect(self._emit_open)
        menu.addAction(open_action)

        x = self._more_button.width() // 2
        pos = self._more_button.mapToGlobal(QPoint(x, self._more_button.height()))
        menu.exec(pos)
