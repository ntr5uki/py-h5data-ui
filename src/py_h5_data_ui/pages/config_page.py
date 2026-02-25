from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout
from qfluentwidgets import BodyLabel, CaptionLabel, LineEdit, PrimaryPushButton, PushButton, StrongBodyLabel

from py_h5_data_ui.services import (
    DEFAULT_FALLBACK_DATASET,
    DEFAULT_PRIMARY_DATASET,
    UISettings,
    load_settings,
    normalize_dataset_path,
    save_settings,
)

from .base_page import BasePage


class ConfigPage(BasePage):
    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="config",
            title="Config",
            description="Configure dataset paths used by card thumbnail preview.",
            parent=parent,
        )

        self._settings = load_settings()
        self._build_ui()
        self._load_to_form()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self.content_container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        headline = StrongBodyLabel("Thumbnail Dataset Settings", self.content_container)
        detail = BodyLabel(
            "Set primary and fallback dataset path for thumbnail creation.",
            self.content_container,
        )
        detail.setWordWrap(True)

        primary_label = BodyLabel("Primary dataset path", self.content_container)
        self.primary_input = LineEdit(self.content_container)
        self.primary_input.setPlaceholderText(DEFAULT_PRIMARY_DATASET)

        fallback_label = BodyLabel("Fallback dataset path", self.content_container)
        self.fallback_input = LineEdit(self.content_container)
        self.fallback_input.setPlaceholderText(DEFAULT_FALLBACK_DATASET)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        self.save_button = PrimaryPushButton("Save", self.content_container)
        self.reset_button = PushButton("Reset default", self.content_container)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.reset_button)
        button_layout.addStretch(1)

        self.status_label = CaptionLabel("Idle", self.content_container)
        self.status_label.setWordWrap(True)

        self.save_button.clicked.connect(self._on_save_clicked)
        self.reset_button.clicked.connect(self._on_reset_clicked)

        layout.addWidget(headline, 0, Qt.AlignTop)
        layout.addWidget(detail, 0, Qt.AlignTop)
        layout.addWidget(primary_label, 0, Qt.AlignTop)
        layout.addWidget(self.primary_input, 0, Qt.AlignTop)
        layout.addWidget(fallback_label, 0, Qt.AlignTop)
        layout.addWidget(self.fallback_input, 0, Qt.AlignTop)
        layout.addLayout(button_layout)
        layout.addWidget(self.status_label, 0, Qt.AlignTop)
        layout.addStretch(1)

    def _load_to_form(self) -> None:
        self.primary_input.setText(self._settings.thumbnail_primary_dataset)
        self.fallback_input.setText(self._settings.thumbnail_fallback_dataset)

    def _on_save_clicked(self) -> None:
        self._settings = UISettings(
            thumbnail_primary_dataset=normalize_dataset_path(
                self.primary_input.text(), DEFAULT_PRIMARY_DATASET
            ),
            thumbnail_fallback_dataset=normalize_dataset_path(
                self.fallback_input.text(), DEFAULT_FALLBACK_DATASET
            ),
        )
        save_settings(self._settings)
        self._load_to_form()
        self.status_label.setText(
            "Saved. Primary: "
            f"{self._settings.thumbnail_primary_dataset}, "
            f"Fallback: {self._settings.thumbnail_fallback_dataset}"
        )

    def _on_reset_clicked(self) -> None:
        self._settings = UISettings()
        save_settings(self._settings)
        self._load_to_form()
        self.status_label.setText("Reset to default dataset paths.")
