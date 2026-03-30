from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal, Slot
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CheckBox,
    InfoBar,
    LineEdit,
    PrimaryPushButton,
    PushButton,
    ScrollArea,
    SettingCardGroup,
    StrongBodyLabel,
)

from py_h5_data_ui.services import (
    H5SelectableSource,
    H5SourceCardData,
    build_parameter_path_groups,
    build_source_card_data,
    create_thumbnail_from_dataset,
    create_thumbnail_from_h5,
    list_h5_selectable_sources,
    load_settings,
    read_mode_info,
    scan_h5_files,
    select_default_source_index,
)
from py_h5_data_ui.widgets import H5FileCard, H5SourceCard, ParameterAttrGroupCard

from .base_page import BasePage


def _configure_compact_setting_group(group: SettingCardGroup) -> None:
    """Keep group height compact so consecutive groups remain adjacent."""

    group.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    # QFluentWidgets SettingCardGroup uses fixed layout slots:
    # [0]=titleLabel, [1]=spacing, [2]=cardLayout
    group.vBoxLayout.setStretch(2, 0)


class _ScanWorkerSignals(QObject):
    finished = Signal(object, str)
    failed = Signal(str)


class _ScanWorker(QRunnable):
    def __init__(self, folder: str, recursive: bool) -> None:
        super().__init__()
        self.folder = folder
        self.recursive = recursive
        self.signals = _ScanWorkerSignals()

    @Slot()
    def run(self) -> None:
        try:
            file_paths = scan_h5_files(self.folder, recursive=self.recursive)
            folder_display = str(Path(self.folder).resolve())
            try:
                self.signals.finished.emit([str(path) for path in file_paths], folder_display)
            except RuntimeError:
                return
        except (FileNotFoundError, NotADirectoryError) as exc:
            try:
                self.signals.failed.emit(str(exc))
            except RuntimeError:
                return
        except Exception as exc:
            try:
                self.signals.failed.emit(str(exc))
            except RuntimeError:
                return


class ViewerPage(BasePage):
    sig_preview_requested = Signal(str, str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(
            route_key="viewer",
            title="Viewer",
            description="Scan H5 files and request in-app preview in Preview page.",
            parent=parent,
        )

        self._thread_pool = QThreadPool.globalInstance()
        self._scan_running = False
        self._dataset_cards: list[H5SourceCard] = []
        self._parameter_group_cards: list[ParameterAttrGroupCard] = []
        self._current_source_file: str | None = None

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

        self.open_hint = BodyLabel("Open one card to request preview in the Preview page.")
        self.open_hint.setWordWrap(True)

        body_layout = QHBoxLayout()
        body_layout.setSpacing(12)

        left_panel = QWidget(self.content_container)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)

        self.scroll_area = ScrollArea(left_panel)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QWidget{background: transparent; border: none}")

        self.cards_container = QWidget(self.scroll_area)
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setSpacing(6)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setAlignment(Qt.AlignTop)
        self.scroll_area.setWidget(self.cards_container)

        left_layout.addWidget(self.open_hint, 0, Qt.AlignTop)
        left_layout.addWidget(self.scroll_area, 1)

        right_panel = QWidget(self.content_container)
        right_panel.setMinimumWidth(320)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(8)

        self.source_title_label = StrongBodyLabel("Source")
        self.source_file_label = CaptionLabel("File: -")
        self.source_file_label.setWordWrap(True)
        self.source_status_label = CaptionLabel("Select one file card to inspect sources.")
        self.source_status_label.setWordWrap(True)

        self.source_scroll_area = ScrollArea(right_panel)
        self.source_scroll_area.setWidgetResizable(True)
        self.source_scroll_area.setStyleSheet("QWidget{background: transparent; border: none}")
        self.source_cards_container = QWidget(self.source_scroll_area)
        self.source_cards_layout = QVBoxLayout(self.source_cards_container)
        self.source_cards_layout.setSpacing(6)
        self.source_cards_layout.setContentsMargins(0, 0, 0, 0)
        self.source_cards_layout.setAlignment(Qt.AlignTop)
        self.source_scroll_area.setWidget(self.source_cards_container)

        right_layout.addWidget(self.source_title_label, 0, Qt.AlignTop)
        right_layout.addWidget(self.source_file_label, 0, Qt.AlignTop)
        right_layout.addWidget(self.source_status_label, 0, Qt.AlignTop)
        right_layout.addWidget(self.source_scroll_area, 1)

        body_layout.addWidget(left_panel, 3)
        body_layout.addWidget(right_panel, 2)

        layout.addLayout(toolbar)
        layout.addWidget(self.status_label, 0, Qt.AlignTop)
        layout.addLayout(body_layout, 1)

    def _on_browse_clicked(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select folder containing h5 files",
            self.path_input.text().strip() or str(Path.cwd()),
        )
        if folder:
            self.path_input.setText(folder)

    def _on_scan_clicked(self) -> None:
        if self._scan_running:
            return

        folder = self.path_input.text().strip()
        recursive = self.recursive_check.isChecked()
        self._clear_cards()
        self._clear_source_cards()
        self.source_file_label.setText("File: -")
        self.source_status_label.setText("Select one file card to inspect sources.")
        self._set_scan_running(True)

        worker = _ScanWorker(folder=folder, recursive=recursive)
        worker.signals.finished.connect(self._on_scan_finished)
        worker.signals.failed.connect(self._on_scan_failed)
        self._thread_pool.start(worker)

    @Slot(str)
    def _on_scan_failed(self, error_message: str) -> None:
        self._set_scan_running(False)
        self.status_label.setText(error_message)
        InfoBar.error(
            title="Scan failed",
            content=error_message,
            duration=3000,
            parent=self,
        )

    @Slot(object, str)
    def _on_scan_finished(self, file_paths: object, folder_display: str) -> None:
        self._set_scan_running(False)
        path_list = [Path(path) for path in file_paths] if isinstance(file_paths, list) else []
        if not path_list:
            self.status_label.setText("No h5 files found.")
            self.open_hint.setText("No file cards available.")
            return

        settings = load_settings()
        for file_path in path_list:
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
            f"Scanned {len(path_list)} file(s) from: {folder_display}"
        )
        self.open_hint.setText("Open one card to request preview in the Preview page.")

    def _set_scan_running(self, running: bool) -> None:
        self._scan_running = running
        self.scan_button.setEnabled(not running)
        self.browse_button.setEnabled(not running)
        self.path_input.setEnabled(not running)
        self.recursive_check.setEnabled(not running)
        if running:
            self.status_label.setText("Scanning...")

    def _clear_cards(self) -> None:
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _on_open_h5(self, file_path: str) -> None:
        selected_source = self._refresh_source_panel(file_path)
        if selected_source is None:
            return

        self._mark_selected_source(selected_source)
        source_display = self._source_display_text(selected_source)
        self.open_hint.setText(
            f"Selected source: {file_path} [{source_display}] "
            "(click Open on a source card to preview)"
        )
        self.status_label.setText(
            f"Source ready: {Path(file_path).name} ({source_display})"
        )

    def _on_dataset_card_open_clicked(
        self, file_path: str, source_path: str, source_kind: str
    ) -> None:
        self._mark_selected_dataset(source_path)
        self._clear_parameter_selection()
        self.sig_preview_requested.emit(file_path, source_path, source_kind)
        self.open_hint.setText(f"Requested preview: {file_path} [{source_path}]")
        self.status_label.setText(
            f"Opening in Preview: {Path(file_path).name} ({source_path})"
        )

    def _on_parameter_item_open_clicked(
        self, file_path: str, source_path: str, source_kind: str, attr_key: str
    ) -> None:
        self._clear_dataset_selection()
        self._mark_selected_parameter(source_path, attr_key)
        self.sig_preview_requested.emit(file_path, source_path, source_kind)
        source_display = f"{source_path}@{attr_key}"
        self.open_hint.setText(f"Requested preview: {file_path} [{source_display}]")
        self.status_label.setText(
            f"Opening in Preview: {Path(file_path).name} ({source_display})"
        )

    def _refresh_source_panel(self, file_path: str) -> H5SelectableSource | None:
        self._current_source_file = file_path
        self.source_file_label.setText(f"File: {Path(file_path).name}")

        try:
            sources = list_h5_selectable_sources(file_path)
        except (FileNotFoundError, OSError) as exc:
            self._clear_source_cards()
            self.source_status_label.setText(str(exc))
            InfoBar.error(
                title="Source scan failed",
                content=str(exc),
                duration=3500,
                parent=self,
            )
            return None

        if not sources:
            self._clear_source_cards()
            self.source_status_label.setText("No sources found in selected file.")
            InfoBar.warning(
                title="No sources",
                content="No dataset or parameter was found in this file.",
                duration=3000,
                parent=self,
            )
            return None

        cards = self._build_source_cards(file_path, sources)
        self._clear_source_cards()
        self._render_source_sections(file_path, sources, cards)

        default_index = select_default_source_index(sources)
        dataset_count = len([src for src in sources if src.kind == "dataset"])
        parameter_count = len(sources) - dataset_count
        self.source_status_label.setText(
            f"Loaded {len(sources)} source(s): {dataset_count} dataset, "
            f"{parameter_count} parameter."
        )
        return sources[default_index]

    def _render_source_sections(
        self,
        file_path: str,
        sources: list[H5SelectableSource],
        cards: list[H5SourceCardData],
    ) -> None:
        dataset_group = SettingCardGroup("Datasets", self.source_cards_container)
        _configure_compact_setting_group(dataset_group)
        dataset_pairs = [
            (source, card_data)
            for source, card_data in zip(sources, cards)
            if source.kind == "dataset"
        ]
        if dataset_pairs:
            for source, card_data in dataset_pairs:
                thumbnail = create_thumbnail_from_dataset(file_path, source.path, size=(68, 68))
                card = H5SourceCard(
                    source_data=card_data,
                    thumbnail=thumbnail,
                    selected=False,
                    parent=dataset_group,
                )
                card.sig_open_source.connect(
                    lambda path, kind, fp=file_path: self._on_dataset_card_open_clicked(
                        fp, path, kind
                    )
                )
                dataset_group.addSettingCard(card)
                self._dataset_cards.append(card)
        else:
            dataset_group.addSettingCard(self._build_empty_section_widget("No datasets found."))
        self.source_cards_layout.addWidget(dataset_group)

        parameter_group = SettingCardGroup("Parameters", self.source_cards_container)
        _configure_compact_setting_group(parameter_group)
        parameter_groups = build_parameter_path_groups(cards)
        if parameter_groups:
            for group_data in parameter_groups:
                card = ParameterAttrGroupCard(group_data=group_data, parent=parameter_group)
                card.sig_open_source.connect(
                    lambda path, kind, attr_key, fp=file_path: self._on_parameter_item_open_clicked(
                        fp, path, kind, attr_key
                    )
                )
                parameter_group.addSettingCard(card)
                self._parameter_group_cards.append(card)
        else:
            parameter_group.addSettingCard(self._build_empty_section_widget("No parameters found."))
        self.source_cards_layout.addWidget(parameter_group)

    def _build_empty_section_widget(self, text: str) -> QWidget:
        widget = QWidget(self.source_cards_container)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(0)
        label = CaptionLabel(text, widget)
        label.setWordWrap(True)
        layout.addWidget(label)
        return widget

    def _build_source_cards(
        self, file_path: str, sources: list[H5SelectableSource]
    ) -> list[H5SourceCardData]:
        try:
            return build_source_card_data(file_path, sources)
        except (FileNotFoundError, OSError, KeyError, ValueError) as exc:
            InfoBar.warning(
                title="Source details degraded",
                content=f"Using minimal source cards due to read error: {exc}",
                duration=3500,
                parent=self,
            )
            return [self._fallback_card_data(source) for source in sources]

    def _fallback_card_data(self, source: H5SelectableSource) -> H5SourceCardData:
        subtitle = source.path if source.kind == "dataset" else f"{source.path}@{source.attr_key}"
        return H5SourceCardData(
            kind=source.kind,
            path=source.path,
            attr_key=source.attr_key,
            title=source.display_text,
            subtitle=subtitle,
            shape_text=None,
            dtype_text=None,
            value_kind=None,
            value_count=None,
            value_lines=[],
            value_summary="Unavailable",
        )

    def _clear_source_cards(self) -> None:
        self._dataset_cards = []
        self._parameter_group_cards = []
        while self.source_cards_layout.count():
            item = self.source_cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _mark_selected_source(self, source: H5SelectableSource) -> None:
        if source.kind == "dataset":
            self._mark_selected_dataset(source.path)
            self._clear_parameter_selection()
            return

        self._clear_dataset_selection()
        if source.attr_key is not None:
            self._mark_selected_parameter(source.path, source.attr_key)

    def _mark_selected_dataset(self, selected_path: str) -> None:
        for card in self._dataset_cards:
            card.set_selected(card.source_path == selected_path)

    def _clear_dataset_selection(self) -> None:
        for card in self._dataset_cards:
            card.set_selected(False)

    def _mark_selected_parameter(self, selected_path: str, attr_key: str) -> None:
        for group_card in self._parameter_group_cards:
            group_card.set_selected_item(selected_path, attr_key)

    def _clear_parameter_selection(self) -> None:
        for group_card in self._parameter_group_cards:
            group_card.clear_selection()

    def _source_display_text(self, source: H5SelectableSource) -> str:
        if source.kind == "parameter" and source.attr_key:
            return f"{source.path}@{source.attr_key}"
        return source.path
