from __future__ import annotations

from pathlib import Path

import numpy as np

from py_h5_data_ui.services import (
    DEFAULT_VIEWER_DATASET,
    load_viewer_volume,
    normalize_dataset_path,
)


class PreviewSessionController:
    """Manage preview state, paging boundaries, and frame access."""

    def __init__(self, default_dataset: str = DEFAULT_VIEWER_DATASET) -> None:
        self._default_dataset = normalize_dataset_path(default_dataset, DEFAULT_VIEWER_DATASET)
        self._dataset_path = self._default_dataset
        self._current_file_path: str | None = None
        self._volume: np.ndarray | None = None
        self._current_page = 0

    @property
    def dataset_path(self) -> str:
        return self._dataset_path

    @property
    def current_file_path(self) -> str | None:
        return self._current_file_path

    @property
    def current_page(self) -> int:
        return self._current_page

    @property
    def frame_count(self) -> int:
        if self._volume is None:
            return 0
        return int(self._volume.shape[0])

    @property
    def max_page(self) -> int:
        return max(0, self.frame_count - 1)

    def has_volume(self) -> bool:
        return self._volume is not None

    def clear_volume(self) -> None:
        self._volume = None
        self._current_page = 0

    def set_dataset_path(self, dataset_path: str | None) -> str:
        self._dataset_path = normalize_dataset_path(dataset_path, self._default_dataset)
        return self._dataset_path

    def set_volume(self, volume: np.ndarray) -> np.ndarray:
        normalized = self._normalize_volume(volume)
        if normalized.shape[0] <= 0:
            raise ValueError("Volume has no frames.")

        self._volume = normalized
        self._current_page = 0
        return normalized

    def open_file(self, file_path: str | Path, dataset_path: str | None = None) -> np.ndarray:
        resolved_path = str(Path(file_path))
        resolved_dataset = normalize_dataset_path(dataset_path, self._dataset_path)

        self._current_file_path = resolved_path
        self._dataset_path = resolved_dataset

        try:
            volume = load_viewer_volume(resolved_path, dataset_path=resolved_dataset)
        except (FileNotFoundError, KeyError, OSError, ValueError):
            self.clear_volume()
            raise

        return self.set_volume(volume)

    def reload_current(self, dataset_path: str | None = None) -> np.ndarray:
        if not self._current_file_path:
            raise RuntimeError("No file is currently opened.")
        return self.open_file(self._current_file_path, dataset_path=dataset_path)

    def set_page(self, page: int) -> int:
        if self.frame_count <= 0:
            self._current_page = 0
            return self._current_page

        self._current_page = max(0, min(int(page), self.max_page))
        return self._current_page

    def step(self, delta: int) -> int:
        if self.frame_count <= 0:
            self._current_page = 0
            return self._current_page

        return self.set_page(self._current_page + int(delta))

    def current_frame(self) -> np.ndarray | None:
        if self._volume is None:
            return None
        return self._volume[self._current_page]

    @staticmethod
    def _normalize_volume(volume: np.ndarray) -> np.ndarray:
        data = np.asarray(volume, dtype=np.float32)
        if data.ndim < 2:
            raise ValueError("Dataset must have at least 2 dimensions.")

        if data.ndim == 2:
            return data[np.newaxis, ...]
        if data.ndim == 3:
            return data

        height, width = data.shape[-2], data.shape[-1]
        frames = int(np.prod(data.shape[:-2]))
        return data.reshape(frames, height, width)
