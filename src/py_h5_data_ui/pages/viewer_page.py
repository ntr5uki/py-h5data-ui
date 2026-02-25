from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CheckBox,
    LineEdit,
    PrimaryPushButton,
    PushButton,
    ScrollArea,
    StrongBodyLabel,
)

from py_h5_data_ui.services import (
    create_thumbnail_from_h5,
    load_settings,
    read_mode_info,
    scan_h5_files,
)
from py_h5_data_ui.widgets import H5FileCard

from .base_page import BasePage


class ViewerPage(BasePage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="viewer",
            title="Viewer",
            description="Scan H5 files from a folder path and preview them as cards.",
            parent=parent,
        )

        self._build_ui()
        self._on_scan_clicked()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.path_input = LineEdit(self.content_container)
        self.path_input.setPlaceholderText("Folder path containing .h5 files")
        self.path_input.setText(str(Path.cwd()))

        self.browse_button = PushButton("Browse")
        self.recursive_check = CheckBox("Recursive")
        self.scan_button = PrimaryPushButton("Scan")

        self.browse_button.clicked.connect(self._on_browse_clicked)
        self.scan_button.clicked.connect(self._on_scan_clicked)

        toolbar.addWidget(self.path_input, 1)
        toolbar.addWidget(self.browse_button)
        toolbar.addWidget(self.recursive_check)
        toolbar.addWidget(self.scan_button)

        self.status_label = CaptionLabel("Idle")
        self.status_label.setWordWrap(True)
        self.open_hint = BodyLabel("Click card open to continue with viewer integration.")
        self.open_hint.setWordWrap(True)

        self.scroll_area = ScrollArea(self.content_container)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QWidget{background: transparent; border: none}")

        self.cards_container = QWidget(self.scroll_area)
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setSpacing(6)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setAlignment(Qt.AlignTop)

        self.scroll_area.setWidget(self.cards_container)

        layout.addLayout(toolbar)
        layout.addWidget(self.status_label, 0, Qt.AlignTop)
        layout.addWidget(self.open_hint, 0, Qt.AlignTop)
        layout.addWidget(self.scroll_area, 1)

    def _on_browse_clicked(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select folder containing h5 files",
            self.path_input.text().strip() or str(Path.cwd()),
        )
        if folder:
            self.path_input.setText(folder)

    def _on_scan_clicked(self) -> None:
        folder = self.path_input.text().strip()
        recursive = self.recursive_check.isChecked()
        self._clear_cards()

        try:
            file_paths = scan_h5_files(folder, recursive=recursive)
        except (FileNotFoundError, NotADirectoryError) as exc:
            self.status_label.setText(str(exc))
            return

        if not file_paths:
            self.status_label.setText("No h5 files found.")
            return

        settings = load_settings()
        for file_path in file_paths:
            mode_info = read_mode_info(file_path)
            mode_name = str(mode_info.get("mode_name", "Unknown mode"))
            thumbnail = create_thumbnail_from_h5(
                file_path=file_path,
                primary_dataset=settings.thumbnail_primary_dataset,
                fallback_dataset=settings.thumbnail_fallback_dataset,
                size=(80, 80),
            )
            card = H5FileCard(file_path=file_path, thumbnail=thumbnail, mode_name=mode_name)
            card.sig_open_h5.connect(self._on_open_h5)
            self.cards_layout.addWidget(card)

        self.status_label.setText(
            f"Scanned {len(file_paths)} file(s) from: {Path(folder).resolve()}"
        )

    def _clear_cards(self) -> None:
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _on_open_h5(self, file_path: str) -> None:
        self.open_hint.setText(f"Selected file: {file_path}")
