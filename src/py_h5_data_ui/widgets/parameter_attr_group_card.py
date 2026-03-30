from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    SimpleExpandGroupSettingCard,
    TransparentPushButton,
)
from qfluentwidgets import FluentIcon as FIF

from py_h5_data_ui.services import ParameterAttrGroupData, ParameterGroupItemData


class ParameterGroupItemRow(QWidget):
    """One parameter row in a path-based group."""

    sig_open_requested = Signal(str, str, str)

    def __init__(self, item_data: ParameterGroupItemData, parent=None) -> None:
        super().__init__(parent)
        self.item_data = item_data
        self._selected = False
        self._build_ui()
        self.set_selected(False)

    @property
    def source_path(self) -> str:
        return self.item_data.path

    @property
    def attr_key(self) -> str:
        return self.item_data.attr_key

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        if selected:
            self.setStyleSheet(
                "QWidget{background: rgba(59, 130, 246, 0.10);"
                "border: 1px solid rgba(59, 130, 246, 0.35); border-radius: 6px;}"
            )
        else:
            self.setStyleSheet(
                "QWidget{background: transparent; border: 1px solid transparent; border-radius: 6px;}"
            )

    def _build_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        key_label = BodyLabel(self.item_data.attr_key, self)
        key_label.setWordWrap(True)
        summary_label = CaptionLabel(self.item_data.summary_text, self)
        summary_label.setWordWrap(True)

        text_layout.addWidget(key_label)
        text_layout.addWidget(summary_label)
        layout.addLayout(text_layout, 1)

        open_button = TransparentPushButton(FIF.VIEW, "Open", self)
        open_button.clicked.connect(self._emit_open)
        layout.addWidget(open_button)

    def _emit_open(self) -> None:
        self.sig_open_requested.emit(self.source_path, self.item_data.source_kind, self.attr_key)


class ParameterAttrGroupCard(SimpleExpandGroupSettingCard):
    """Expandable parameter group card keyed by source path."""

    sig_open_source = Signal(str, str, str)

    def __init__(self, group_data: ParameterAttrGroupData, parent=None) -> None:
        super().__init__(QIcon(), group_data.group_path, f"({group_data.count})", parent)
        self.group_data = group_data
        self._rows: list[ParameterGroupItemRow] = []
        self._build_rows()
        self.setExpand(False)

    def _build_rows(self) -> None:
        for item in self.group_data.items:
            row = ParameterGroupItemRow(item, self.view)
            row.sig_open_requested.connect(self._emit_open_source)
            self.addGroupWidget(row)
            self._rows.append(row)

    def set_selected_item(self, source_path: str, attr_key: str) -> bool:
        matched = False
        for row in self._rows:
            is_selected = row.source_path == source_path and row.attr_key == attr_key
            row.set_selected(is_selected)
            matched = matched or is_selected

        if matched:
            self.setExpand(True)

        return matched

    def clear_selection(self) -> None:
        for row in self._rows:
            row.set_selected(False)

    def _emit_open_source(self, source_path: str, source_kind: str, attr_key: str) -> None:
        self.set_selected_item(source_path, attr_key)
        self.sig_open_source.emit(source_path, source_kind, attr_key)
