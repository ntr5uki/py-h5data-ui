from __future__ import annotations

import logging
from pathlib import Path

import h5py
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap, QTransform

from oct_h5_base.services import (
    DEFAULT_FALLBACK_DATASET,
    DEFAULT_PRIMARY_DATASET,
    normalize_dataset_path,
)

LOGGER = logging.getLogger(__name__)


def create_default_thumbnail(size: tuple[int, int] = (80, 80)) -> QPixmap:
    """Create a gray fallback thumbnail."""

    pixmap = QPixmap(size[0], size[1])
    pixmap.fill(Qt.gray)
    return pixmap


def _dataset_exists(h5_file: h5py.File, dataset_path: str) -> bool:
    if dataset_path in h5_file:
        return True
    alias = dataset_path.lstrip("/")
    return alias in h5_file


def _open_dataset(h5_file: h5py.File, dataset_path: str):
    if dataset_path in h5_file:
        return h5_file[dataset_path]
    alias = dataset_path.lstrip("/")
    return h5_file[alias]


def _pick_2d_frame(dataset_data: np.ndarray) -> np.ndarray | None:
    """Convert dataset data to one 2D frame for preview."""

    if dataset_data.ndim == 2:
        return dataset_data
    if dataset_data.ndim < 2:
        return None

    frame = dataset_data[dataset_data.shape[0] // 2]
    while frame.ndim > 2:
        frame = frame[0]
    if frame.ndim != 2:
        return None
    return frame


def _to_u8(image_data: np.ndarray) -> np.ndarray:
    array = np.asarray(image_data, dtype=np.float64)
    finite_mask = np.isfinite(array)
    if not finite_mask.any():
        return np.zeros_like(array, dtype=np.uint8)

    finite_values = array[finite_mask]
    min_val = float(finite_values.min())
    max_val = float(finite_values.max())
    if max_val <= min_val:
        return np.zeros_like(array, dtype=np.uint8)

    scaled = (array - min_val) * (255.0 / (max_val - min_val))
    scaled = np.clip(scaled, 0, 255)
    scaled[~finite_mask] = 0
    return scaled.astype(np.uint8)


def _build_pixmap(gray_u8: np.ndarray, size: tuple[int, int]) -> QPixmap:
    image_u8 = np.ascontiguousarray(gray_u8)
    height, width = image_u8.shape
    bytes_per_line = width
    q_image = QImage(
        image_u8.data,
        width,
        height,
        bytes_per_line,
        QImage.Format_Grayscale8,
    ).copy()

    pixmap = QPixmap.fromImage(q_image)
    transform = QTransform()
    transform.rotate(90)
    rotated = pixmap.transformed(transform, Qt.SmoothTransformation)
    return rotated.scaled(size[0], size[1], Qt.KeepAspectRatio, Qt.SmoothTransformation)


def create_thumbnail_from_h5(
    file_path: str | Path,
    primary_dataset: str = DEFAULT_PRIMARY_DATASET,
    fallback_dataset: str = DEFAULT_FALLBACK_DATASET,
    size: tuple[int, int] = (80, 80),
) -> QPixmap:
    """Create thumbnail from H5 by primary/fallback dataset strategy."""

    path = Path(file_path)
    if not path.exists():
        return create_default_thumbnail(size)

    primary = normalize_dataset_path(primary_dataset, DEFAULT_PRIMARY_DATASET)
    fallback = normalize_dataset_path(fallback_dataset, DEFAULT_FALLBACK_DATASET)

    try:
        with h5py.File(path, "r") as h5_file:
            chosen_dataset = None
            for dataset_path in (primary, fallback):
                if not _dataset_exists(h5_file, dataset_path):
                    continue
                data = np.asarray(_open_dataset(h5_file, dataset_path))
                frame = _pick_2d_frame(data)
                if frame is None:
                    continue
                chosen_dataset = frame
                break

            if chosen_dataset is None:
                return create_default_thumbnail(size)

            gray_u8 = _to_u8(chosen_dataset)
            return _build_pixmap(gray_u8, size)
    except OSError as exc:
        LOGGER.warning("Failed to create thumbnail for %s: %s", path, exc)
        return create_default_thumbnail(size)


def create_thumbnail_from_dataset(
    file_path: str | Path,
    dataset_path: str,
    size: tuple[int, int] = (80, 80),
) -> QPixmap:
    """Create thumbnail from a specific H5 dataset path."""

    path = Path(file_path)
    if not path.exists():
        return create_default_thumbnail(size)

    normalized_dataset = normalize_dataset_path(dataset_path, dataset_path)
    try:
        with h5py.File(path, "r") as h5_file:
            if not _dataset_exists(h5_file, normalized_dataset):
                return create_default_thumbnail(size)

            data = np.asarray(_open_dataset(h5_file, normalized_dataset))
            frame = _pick_2d_frame(data)
            if frame is None:
                return create_default_thumbnail(size)

            gray_u8 = _to_u8(frame)
            return _build_pixmap(gray_u8, size)
    except OSError as exc:
        LOGGER.warning(
            "Failed to create dataset thumbnail for %s:%s - %s",
            path,
            normalized_dataset,
            exc,
        )
        return create_default_thumbnail(size)
