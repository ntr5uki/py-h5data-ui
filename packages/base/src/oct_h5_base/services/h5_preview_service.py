from __future__ import annotations

from pathlib import Path

import h5py
import numpy as np

from .settings_service import normalize_dataset_path

DEFAULT_VIEWER_DATASET = "/OCT"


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


def _normalize_volume(data: np.ndarray) -> np.ndarray:
    """Convert raw dataset array to [frames, height, width] float32."""

    if data.ndim < 2:
        raise ValueError("数据集维度至少为 2。")

    if data.ndim == 2:
        volume = data[np.newaxis, ...]
    elif data.ndim == 3:
        volume = data
    else:
        height, width = data.shape[-2], data.shape[-1]
        frames = int(np.prod(data.shape[:-2]))
        volume = data.reshape(frames, height, width)

    return np.asarray(volume, dtype=np.float32)


def load_viewer_volume(
    file_path: str | Path,
    dataset_path: str = DEFAULT_VIEWER_DATASET,
) -> np.ndarray:
    """Load one H5 dataset and normalize it to [frames, height, width]."""

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"H5 文件不存在：{path}")

    normalized_dataset = normalize_dataset_path(dataset_path, DEFAULT_VIEWER_DATASET)

    try:
        with h5py.File(path, "r") as h5_file:
            if not _dataset_exists(h5_file, normalized_dataset):
                raise KeyError(f"未找到数据集：{normalized_dataset}")
            raw = np.asarray(_open_dataset(h5_file, normalized_dataset))
    except OSError as exc:
        raise OSError(f"读取 H5 文件失败：{path}") from exc

    if raw.size == 0:
        raise ValueError(f"数据集为空：{normalized_dataset}")

    return _normalize_volume(raw)
