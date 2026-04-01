from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    FluentIcon as FIF,
    IconWidget,
    StrongBodyLabel,
    TransparentPushButton,
)

from oct_h5_base.services import H5SourceCardData
from oct_h5_ctrlui.services import create_default_thumbnail


class H5SourceCard(CardWidget):
    """Card component for one selectable source in Viewer side panel."""

    sig_open_source = Signal(str, str)  # source_path, source_kind

    def __init__(
        self,
        source_data: H5SourceCardData,
        thumbnail: QPixmap | None = None,
        selected: bool = False,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.source_data = source_data
        self._selected = selected
        self._build_ui(thumbnail)
        self._apply_stable_height()
        self.set_selected(selected)

    @property
    def source_path(self) -> str:
        return self.source_data.path

    @property
    def source_kind(self) -> str:
        return self.source_data.kind

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        if selected:
            self.setStyleSheet("CardWidget{border: 1px solid #3b82f6;}")
        else:
            self.setStyleSheet("")

    def _build_ui(self, thumbnail: QPixmap | None) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)

        if self.source_data.kind == "dataset":
            pixmap = thumbnail or create_default_thumbnail((68, 68))
            thumb_widget = IconWidget(QIcon(pixmap))
            thumb_widget.setFixedSize(68, 68)
            layout.addWidget(thumb_widget)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = StrongBodyLabel(self.source_data.title)
        title_label.setWordWrap(True)
        text_layout.addWidget(title_label)

        path_text = self.source_data.subtitle or self.source_data.path
        path_label = CaptionLabel(path_text)
        path_label.setWordWrap(True)
        text_layout.addWidget(path_label)

        if self.source_data.kind == "dataset":
            if self.source_data.shape_text:
                shape_label = CaptionLabel(f"形状：{self.source_data.shape_text}")
                shape_label.setWordWrap(True)
                text_layout.addWidget(shape_label)
            if self.source_data.dtype_text:
                dtype_label = CaptionLabel(f"类型：{self.source_data.dtype_text}")
                dtype_label.setWordWrap(True)
                text_layout.addWidget(dtype_label)
            if not self.source_data.shape_text and not self.source_data.dtype_text:
                meta_label = CaptionLabel("数据集")
                meta_label.setWordWrap(True)
                text_layout.addWidget(meta_label)
        else:
            if self.source_data.value_summary:
                summary_label = CaptionLabel(self.source_data.value_summary)
                summary_label.setWordWrap(True)
                text_layout.addWidget(summary_label)
            for line in self.source_data.value_lines:
                value_label = BodyLabel(line)
                value_label.setWordWrap(True)
                text_layout.addWidget(value_label)

        layout.addLayout(text_layout, 1)

        open_button = TransparentPushButton(FIF.VIEW, "打开")
        open_button.setMinimumWidth(64)
        open_button.clicked.connect(self._emit_open_source)
        layout.addWidget(open_button)

    def _emit_open_source(self) -> None:
        self.sig_open_source.emit(self.source_path, self.source_kind)

    def _apply_stable_height(self) -> None:
        # SettingCardGroup uses widget.height() for layout, not sizeHint().
        # Pin a reasonable height to avoid cards being vertically collapsed.
        min_height = 88 if self.source_data.kind == "dataset" else 72
        self.setFixedHeight(max(self.sizeHint().height(), min_height))
