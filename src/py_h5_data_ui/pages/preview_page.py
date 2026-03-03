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
import numpy as np
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    ComboBox,
    DoubleSpinBox,
    InfoBar,
    PrimaryPushButton,
    PushButton,
    SpinBox,
    StrongBodyLabel,
    SwitchButton,
)

from py_h5_data_ui.controllers import PreviewSessionController
from py_h5_data_ui.services import (
    DEFAULT_VIEWER_DATASET,
    H5SelectableSource,
    list_h5_selectable_sources,
)

from .base_page import BasePage


class PreviewPage(BasePage):
    """Embedded in-app H5 preview page with paging controls."""

    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="preview",
            title="Preview",
            description="",
            parent=parent,
            show_header=False,
            compact_margins=(8, 8, 8, 8),
        )
        self._session = PreviewSessionController(default_dataset=DEFAULT_VIEWER_DATASET)
        self._transpose_enabled: bool = False
        self._gray_mode: str = "auto"
        self._manual_levels: tuple[float, float] | None = None
        self._current_file_path: str | None = None
        self._current_sources: list[H5SelectableSource] = []
        self._selected_source: H5SelectableSource | None = None

        self._build_ui()
        self._bind_shortcuts()
        self._set_placeholder("Open one file from Viewer to start preview.")
        self._sync_paging_controls()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)

        # Row 1: Source + Reload
        source_toolbar = QHBoxLayout()
        source_toolbar.setSpacing(8)
        source_toolbar.addWidget(StrongBodyLabel("Source", self.content_container))

        self.source_combo = ComboBox(self.content_container)
        self.source_combo.setMinimumWidth(200)
        self.source_combo.currentIndexChanged.connect(self._on_source_changed)

        self.reload_button = PrimaryPushButton("Reload", self.content_container)
        self.reload_button.clicked.connect(self._on_reload_sources)

        source_toolbar.addWidget(self.source_combo, 1)
        source_toolbar.addWidget(self.reload_button)

        # Row 2: Transpose + GrayMode + Percentiles + Apply + Paging
        display_toolbar = QHBoxLayout()
        display_toolbar.setSpacing(6)

        self.transpose_toggle = SwitchButton(self.content_container)
        self.transpose_toggle.setChecked(False)
        self.transpose_toggle.checkedChanged.connect(self._on_transpose_changed)
        display_toolbar.addWidget(CaptionLabel("Transpose", self.content_container))
        display_toolbar.addWidget(self.transpose_toggle)

        display_toolbar.addWidget(CaptionLabel("Gray", self.content_container))
        self.gray_mode_combo = ComboBox(self.content_container)
        self.gray_mode_combo.addItems(["Auto", "Manual"])
        self.gray_mode_combo.setCurrentIndex(0)
        self.gray_mode_combo.currentIndexChanged.connect(self._on_gray_mode_changed)
        display_toolbar.addWidget(self.gray_mode_combo)

        self.low_pct_spin = DoubleSpinBox(self.content_container)
        self.low_pct_spin.setRange(0.0, 100.0)
        self.low_pct_spin.setDecimals(1)
        self.low_pct_spin.setSingleStep(0.1)
        self.low_pct_spin.setValue(1.0)
        self.low_pct_spin.setFixedWidth(140)
        self.low_pct_spin.setEnabled(False)

        self.high_pct_spin = DoubleSpinBox(self.content_container)
        self.high_pct_spin.setRange(0.0, 100.0)
        self.high_pct_spin.setDecimals(1)
        self.high_pct_spin.setSingleStep(0.1)
        self.high_pct_spin.setValue(99.0)
        self.high_pct_spin.setFixedWidth(140)
        self.high_pct_spin.setEnabled(False)

        self.apply_levels_button = PushButton("Apply", self.content_container)
        self.apply_levels_button.setFixedWidth(60)
        self.apply_levels_button.setEnabled(False)
        self.apply_levels_button.clicked.connect(self._on_apply_levels)

        display_toolbar.addWidget(CaptionLabel("%L", self.content_container))
        display_toolbar.addWidget(self.low_pct_spin)
        display_toolbar.addWidget(CaptionLabel("%H", self.content_container))
        display_toolbar.addWidget(self.high_pct_spin)
        display_toolbar.addWidget(self.apply_levels_button)

        display_toolbar.addStretch(1)

        self.prev_button = PushButton("Prev", self.content_container)
        self.next_button = PushButton("Next", self.content_container)
        self.prev_button.clicked.connect(self._on_prev_clicked)
        self.next_button.clicked.connect(self._on_next_clicked)

        self.page_spinbox = SpinBox(self.content_container)
        self.page_spinbox.setRange(0, 0)
        self.page_spinbox.setEnabled(False)
        self.page_spinbox.valueChanged.connect(self._on_page_changed)
        self.page_total_label = CaptionLabel("/ 0", self.content_container)

        display_toolbar.addWidget(self.prev_button)
        display_toolbar.addWidget(self.next_button)
        display_toolbar.addWidget(CaptionLabel("Page", self.content_container))
        display_toolbar.addWidget(self.page_spinbox)
        display_toolbar.addWidget(self.page_total_label)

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

        layout.addLayout(source_toolbar)
        layout.addLayout(display_toolbar)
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

        self._current_file_path = file_path
        self.file_label.setText(f"File: {Path(file_path)}")
        self._refresh_sources_for_file(file_path)

    def _refresh_sources_for_file(self, file_path: str) -> None:
        try:
            sources = list_h5_selectable_sources(file_path)
        except (FileNotFoundError, OSError) as exc:
            self._on_preview_error(title="Scan failed", message=str(exc))
            self._current_sources = []
            return

        self._current_sources = sources
        self.source_combo.blockSignals(True)
        self.source_combo.clear()
        for src in sources:
            self.source_combo.addItem(src.display_text)
        self.source_combo.blockSignals(False)

        if not sources:
            self._set_placeholder("No datasets or parameters found in this file.")
            self.status_label.setText("No sources found.")
            self._selected_source = None
            return

        default_idx = self._find_default_source_index(sources)
        self.source_combo.setCurrentIndex(default_idx)
        self._on_source_changed(default_idx)

    def _find_default_source_index(self, sources: list[H5SelectableSource]) -> int:
        for i, src in enumerate(sources):
            if src.kind == "dataset" and src.path == "/OCT":
                return i
        for i, src in enumerate(sources):
            if src.kind == "dataset":
                return i
        return 0

    def _on_source_changed(self, index: int) -> None:
        if index < 0 or index >= len(self._current_sources):
            return

        source = self._current_sources[index]
        self._selected_source = source
        self._manual_levels = None

        if source.kind == "parameter":
            self._render_parameter_placeholder(source)
            return

        if not self._current_file_path:
            return

        try:
            self._session.open_file(self._current_file_path, dataset_path=source.path)
        except (FileNotFoundError, KeyError, OSError, ValueError) as exc:
            self._on_preview_error(title="Open failed", message=str(exc))
            return

        self._render_current_frame()
        self.status_label.setText(
            f"Loaded {self._session.frame_count} frame(s) from {source.path}."
        )

    def _render_parameter_placeholder(self, source: H5SelectableSource) -> None:
        self._session.clear_volume()
        self._set_placeholder(f"Parameter preview not implemented.\n{source.display_text}")
        self.status_label.setText("Parameter selected (preview not available).")
        self._sync_paging_controls()
        InfoBar.info(
            title="Parameter selected",
            content="Parameter visualization is not yet implemented.",
            duration=3000,
            parent=self,
        )

    def _on_reload_sources(self) -> None:
        if not self._current_file_path:
            InfoBar.warning(
                title="No file loaded",
                content="Open one file from Viewer before reloading.",
                duration=3000,
                parent=self,
            )
            return
        self._refresh_sources_for_file(self._current_file_path)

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

        if self._transpose_enabled:
            frame = frame.T

        self.preview_stack.setCurrentWidget(self.image_widget)
        self.image_view.setImage(frame, autoLevels=False)
        self._apply_display_levels(frame)
        self._sync_paging_controls()

    def _apply_display_levels(self, frame: np.ndarray) -> None:
        if self._gray_mode == "auto":
            levels = (float(np.min(frame)), float(np.max(frame)))
        elif self._manual_levels is not None:
            levels = self._manual_levels
        else:
            levels = (float(np.min(frame)), float(np.max(frame)))
        self.image_view.setLevels(min=levels[0], max=levels[1])

    def _on_transpose_changed(self, checked: bool) -> None:
        self._transpose_enabled = checked
        if self._session.frame_count > 0:
            self._render_current_frame()

    def _on_gray_mode_changed(self, index: int) -> None:
        mode = "auto" if index == 0 else "manual"
        self._gray_mode = mode
        is_manual = mode == "manual"
        self.low_pct_spin.setEnabled(is_manual)
        self.high_pct_spin.setEnabled(is_manual)
        self.apply_levels_button.setEnabled(is_manual)
        if mode == "auto":
            self._manual_levels = None
        if self._session.frame_count > 0:
            self._render_current_frame()

    def _on_apply_levels(self) -> None:
        low_pct = self.low_pct_spin.value()
        high_pct = self.high_pct_spin.value()
        if low_pct >= high_pct:
            InfoBar.warning(
                title="Invalid percentile",
                content=f"Low ({low_pct}%) must be less than High ({high_pct}%).",
                duration=3000,
                parent=self,
            )
            return
        frame = self._session.current_frame()
        if frame is None:
            return
        if self._transpose_enabled:
            frame = frame.T
        low_val = float(np.percentile(frame, low_pct))
        high_val = float(np.percentile(frame, high_pct))
        if low_val >= high_val:
            InfoBar.warning(
                title="Constant frame",
                content="Frame has constant values, falling back to Auto.",
                duration=3000,
                parent=self,
            )
            self._manual_levels = None
        else:
            self._manual_levels = (low_val, high_val)
        self._apply_display_levels(frame)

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
