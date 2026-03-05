from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal, Slot
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CheckBox,
    InfoBar,
    LineEdit,
    PrimaryPushButton,
    PushButton,
    ScrollArea,
    StrongBodyLabel,
)

from py_h5_data_ui.services import (
    H5SelectableSource,
    H5SourceCardData,
    build_source_card_data,
    create_thumbnail_from_dataset,
    create_thumbnail_from_h5,
    list_h5_selectable_sources,
    load_settings,
    read_mode_info,
    scan_h5_files,
    select_default_source_index,
)
from py_h5_data_ui.widgets import H5FileCard, H5SourceCard

from .base_page import BasePage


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
        self._source_cards: list[H5SourceCard] = []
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
        selected = self._refresh_source_panel(file_path)
        if selected is None:
            return

        selected_source, selected_index = selected
        self._mark_selected_source(selected_index)
        self.open_hint.setText(
            f"Selected source: {file_path} [{selected_source.path}] "
            "(click Open on a source card to preview)"
        )
        self.status_label.setText(
            f"Source ready: {Path(file_path).name} ({selected_source.path})"
        )

    def _on_source_card_open_clicked(
        self, file_path: str, source_index: int, source_path: str, source_kind: str
    ) -> None:
        self._mark_selected_source(source_index)
        self.sig_preview_requested.emit(file_path, source_path, source_kind)
        self.open_hint.setText(f"Requested preview: {file_path} [{source_path}]")
        self.status_label.setText(
            f"Opening in Preview: {Path(file_path).name} ({source_path})"
        )

    def _refresh_source_panel(
        self, file_path: str
    ) -> tuple[H5SelectableSource, int] | None:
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
        self._source_cards = []

        default_index = select_default_source_index(sources)
        for i, (source, card_data) in enumerate(zip(sources, cards)):
            thumbnail = None
            if source.kind == "dataset":
                thumbnail = create_thumbnail_from_dataset(file_path, source.path, size=(68, 68))
            card = H5SourceCard(
                source_data=card_data,
                thumbnail=thumbnail,
                selected=i == default_index,
                parent=self.source_cards_container,
            )
            card.sig_open_source.connect(
                lambda path, kind, idx=i, fp=file_path: self._on_source_card_open_clicked(
                    fp, idx, path, kind
                )
            )
            self.source_cards_layout.addWidget(card)
            self._source_cards.append(card)

        dataset_count = len([src for src in sources if src.kind == "dataset"])
        parameter_count = len(sources) - dataset_count
        self.source_status_label.setText(
            f"Loaded {len(sources)} source(s): {dataset_count} dataset, "
            f"{parameter_count} parameter."
        )
        return sources[default_index], default_index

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
        self._source_cards = []
        while self.source_cards_layout.count():
            item = self.source_cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _mark_selected_source(self, selected_index: int) -> None:
        for i, card in enumerate(self._source_cards):
            card.set_selected(i == selected_index)
