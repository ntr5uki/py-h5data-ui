"""Service for enumerating selectable sources (datasets and parameters) from H5 files."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import h5py


@dataclass(frozen=True, slots=True)
class H5SelectableSource:
    """Represents a selectable source from an H5 file."""

    kind: Literal["dataset", "parameter"]
    path: str
    attr_key: str | None
    display_text: str


def select_default_source_index(sources: Sequence[H5SelectableSource]) -> int:
    """Select default source index with /OCT dataset priority."""

    if not sources:
        return -1

    for i, src in enumerate(sources):
        if src.kind == "dataset" and src.path == "/OCT":
            return i

    for i, src in enumerate(sources):
        if src.kind == "dataset":
            return i

    return 0


def list_h5_selectable_sources(file_path: str | Path) -> list[H5SelectableSource]:
    """
    Enumerate all selectable sources from an H5 file.

    Args:
        file_path: Path to the H5 file.

    Returns:
        List of H5SelectableSource, sorted with datasets first, then parameters.

    Raises:
        FileNotFoundError: If file does not exist.
        OSError: If H5 file cannot be opened.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    datasets: list[H5SelectableSource] = []
    parameters: list[H5SelectableSource] = []

    try:
        with h5py.File(path, "r") as f:
            _collect_sources(f, datasets, parameters)
    except Exception as e:
        raise OSError(f"Failed to open H5 file: {file_path} - {e}") from e

    datasets.sort(key=lambda s: s.display_text)
    parameters.sort(key=lambda s: s.display_text)
    return datasets + parameters


def _collect_sources(
    node: h5py.Group,
    datasets: list[H5SelectableSource],
    parameters: list[H5SelectableSource],
) -> None:
    """Recursively collect datasets and parameters from H5 node."""
    for attr_key in node.attrs.keys():
        node_path = node.name if node.name.startswith("/") else f"/{node.name}"
        parameters.append(
            H5SelectableSource(
                kind="parameter",
                path=node_path,
                attr_key=attr_key,
                display_text=f"[P] {node_path}@{attr_key}",
            )
        )

    for key in node.keys():
        item = node[key]
        item_path = item.name if item.name.startswith("/") else f"/{item.name}"

        if isinstance(item, h5py.Dataset):
            datasets.append(
                H5SelectableSource(
                    kind="dataset",
                    path=item_path,
                    attr_key=None,
                    display_text=f"[D] {item_path}",
                )
            )
            for attr_key in item.attrs.keys():
                parameters.append(
                    H5SelectableSource(
                        kind="parameter",
                        path=item_path,
                        attr_key=attr_key,
                        display_text=f"[P] {item_path}@{attr_key}",
                    )
                )
        elif isinstance(item, h5py.Group):
            _collect_sources(item, datasets, parameters)
