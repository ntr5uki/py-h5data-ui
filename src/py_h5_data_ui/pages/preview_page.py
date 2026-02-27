from __future__ import annotations

from pathlib import Path

import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    InfoBar,
    LineEdit,
    PrimaryPushButton,
    PushButton,
    SpinBox,
    StrongBodyLabel,
)

from py_h5_data_ui.controllers import PreviewSessionController
from py_h5_data_ui.services import DEFAULT_VIEWER_DATASET

from .base_page import BasePage


class PreviewPage(BasePage):
    """Embedded in-app H5 preview page with paging controls."""

    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="preview",
            title="Preview",
            description="Open H5 file preview in-app with dataset reload and page switching.",
            parent=parent,
        )
        self._session = PreviewSessionController(default_dataset=DEFAULT_VIEWER_DATASET)

        self._build_ui()
        self._bind_shortcuts()
        self._set_placeholder("Open one file from Viewer to start preview.")
        self._sync_paging_controls()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        dataset_toolbar = QHBoxLayout()
        dataset_toolbar.setSpacing(8)
        dataset_toolbar.addWidget(StrongBodyLabel("Dataset", self.content_container))

        self.dataset_input = LineEdit(self.content_container)
        self.dataset_input.setPlaceholderText(DEFAULT_VIEWER_DATASET)
        self.dataset_input.setText(DEFAULT_VIEWER_DATASET)
        self.dataset_input.returnPressed.connect(self.reload_current)

        self.reload_button = PrimaryPushButton("Reload", self.content_container)
        self.reload_button.clicked.connect(self.reload_current)

        dataset_toolbar.addWidget(self.dataset_input, 1)
        dataset_toolbar.addWidget(self.reload_button)

        paging_toolbar = QHBoxLayout()
        paging_toolbar.setSpacing(8)

        self.prev_button = PushButton("Prev", self.content_container)
        self.next_button = PushButton("Next", self.content_container)
        self.prev_button.clicked.connect(self._on_prev_clicked)
        self.next_button.clicked.connect(self._on_next_clicked)

        self.page_spinbox = SpinBox(self.content_container)
        self.page_spinbox.setRange(0, 0)
        self.page_spinbox.setEnabled(False)
        self.page_spinbox.valueChanged.connect(self._on_page_changed)
        self.page_total_label = CaptionLabel("/ 0", self.content_container)

        paging_toolbar.addWidget(self.prev_button)
        paging_toolbar.addWidget(self.next_button)
        paging_toolbar.addStretch(1)
        paging_toolbar.addWidget(CaptionLabel("Page", self.content_container))
        paging_toolbar.addWidget(self.page_spinbox)
        paging_toolbar.addWidget(self.page_total_label)

        self.file_label = CaptionLabel("File: -", self.content_container)
        self.file_label.setWordWrap(True)
        self.status_label = CaptionLabel("Idle", self.content_container)
        self.status_label.setWordWrap(True)

        self.preview_stack = QStackedWidget(self.content_container)

        self.placeholder_widget = QWidget(self.preview_stack)
        placeholder_layout = QVBoxLayout(self.placeholder_widget)
        placeholder_layout.setContentsMargins(20, 20, 20, 20)
        self.placeholder_label = BodyLabel("", self.placeholder_widget)
        self.placeholder_label.setWordWrap(True)
        self.placeholder_label.setAlignment(Qt.AlignCenter)
        placeholder_layout.addStretch(1)
        placeholder_layout.addWidget(self.placeholder_label, 0, Qt.AlignCenter)
        placeholder_layout.addStretch(1)

        self.image_widget = QWidget(self.preview_stack)
        image_layout = QVBoxLayout(self.image_widget)
        image_layout.setContentsMargins(0, 0, 0, 0)
        self.image_view = pg.ImageView(self.image_widget)
        self.image_view.ui.roiBtn.hide()
        self.image_view.ui.menuBtn.hide()
        image_layout.addWidget(self.image_view, 1)

        self.preview_stack.addWidget(self.placeholder_widget)
        self.preview_stack.addWidget(self.image_widget)

        layout.addLayout(dataset_toolbar)
        layout.addLayout(paging_toolbar)
        layout.addWidget(self.file_label, 0, Qt.AlignTop)
        layout.addWidget(self.status_label, 0, Qt.AlignTop)
        layout.addWidget(self.preview_stack, 1)

    def _bind_shortcuts(self) -> None:
        self._shortcut_prev = QShortcut(QKeySequence(Qt.Key_Left), self)
        self._shortcut_prev.setContext(Qt.WidgetWithChildrenShortcut)
        self._shortcut_prev.activated.connect(self._on_prev_shortcut)

        self._shortcut_next = QShortcut(QKeySequence(Qt.Key_Right), self)
        self._shortcut_next.setContext(Qt.WidgetWithChildrenShortcut)
        self._shortcut_next.activated.connect(self._on_next_shortcut)

    def open_file(self, file_path: str) -> None:
        if not file_path:
            return

        dataset_path = self.dataset_input.text().strip() or DEFAULT_VIEWER_DATASET
        try:
            self._session.open_file(file_path, dataset_path=dataset_path)
        except (FileNotFoundError, KeyError, OSError, ValueError) as exc:
            self._on_preview_error(title="Open failed", message=str(exc))
            self.file_label.setText(f"File: {Path(file_path)}")
            return

        self.dataset_input.setText(self._session.dataset_path)
        self.file_label.setText(f"File: {self._session.current_file_path}")
        self._render_current_frame()
        self.status_label.setText(
            f"Loaded {self._session.frame_count} frame(s) from {self._session.dataset_path}."
        )

    def reload_current(self) -> None:
        dataset_path = self.dataset_input.text().strip() or DEFAULT_VIEWER_DATASET
        if not self._session.current_file_path:
            self._set_placeholder("No file is opened. Open one file from Viewer first.")
            self.status_label.setText("No file is opened.")
            self._sync_paging_controls()
            InfoBar.warning(
                title="No file loaded",
                content="Open one file from Viewer before reloading.",
                duration=3000,
                parent=self,
            )
            return

        try:
            self._session.reload_current(dataset_path=dataset_path)
        except (FileNotFoundError, KeyError, OSError, ValueError) as exc:
            self._on_preview_error(title="Reload failed", message=str(exc))
            return

        self.dataset_input.setText(self._session.dataset_path)
        self.file_label.setText(f"File: {self._session.current_file_path}")
        self._render_current_frame()
        self.status_label.setText(
            f"Reloaded {self._session.frame_count} frame(s) from {self._session.dataset_path}."
        )

    def _on_preview_error(self, title: str, message: str) -> None:
        self._set_placeholder(message)
        self.status_label.setText(message)
        self._sync_paging_controls()
        InfoBar.error(
            title=title,
            content=message,
            duration=3500,
            parent=self,
        )

    def _on_page_changed(self, value: int) -> None:
        if self._session.frame_count <= 0:
            return
        if value == self._session.current_page:
            return
        self._session.set_page(value)
        self._render_current_frame()

    def _on_prev_clicked(self) -> None:
        if self._session.frame_count <= 1:
            return
        old_page = self._session.current_page
        self._session.step(-1)
        if self._session.current_page != old_page:
            self._render_current_frame()
        else:
            self._sync_paging_controls()

    def _on_next_clicked(self) -> None:
        if self._session.frame_count <= 1:
            return
        old_page = self._session.current_page
        self._session.step(+1)
        if self._session.current_page != old_page:
            self._render_current_frame()
        else:
            self._sync_paging_controls()

    def _on_prev_shortcut(self) -> None:
        if self._is_text_input_focused():
            return
        self._on_prev_clicked()

    def _on_next_shortcut(self) -> None:
        if self._is_text_input_focused():
            return
        self._on_next_clicked()

    def _is_text_input_focused(self) -> bool:
        focused = QApplication.focusWidget()
        return isinstance(focused, QLineEdit)

    def _render_current_frame(self) -> None:
        frame = self._session.current_frame()
        if frame is None:
            self._set_placeholder("No preview data.")
            self._sync_paging_controls()
            return

        self.preview_stack.setCurrentWidget(self.image_widget)
        self.image_view.setImage(frame, autoLevels=False)
        self._sync_paging_controls()

    def _sync_paging_controls(self) -> None:
        frame_count = self._session.frame_count
        current_page = self._session.current_page if frame_count > 0 else 0
        max_page = self._session.max_page if frame_count > 0 else 0
        multi_frame = frame_count > 1

        self.page_spinbox.blockSignals(True)
        self.page_spinbox.setRange(0, max_page)
        self.page_spinbox.setValue(current_page)
        self.page_spinbox.setEnabled(multi_frame)
        self.page_spinbox.blockSignals(False)

        self.prev_button.setEnabled(multi_frame and current_page > 0)
        self.next_button.setEnabled(multi_frame and current_page < max_page)
        self.page_total_label.setText(f"/ {max_page}")

    def _set_placeholder(self, message: str) -> None:
        self.placeholder_label.setText(message)
        self.preview_stack.setCurrentWidget(self.placeholder_widget)
