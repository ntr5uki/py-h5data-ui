"""Build source card presentation models from H5 sources."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import h5py
import numpy as np

from .h5_selectable_source_service import H5SelectableSource


@dataclass(frozen=True, slots=True)
class H5SourceCardData:
    """Lightweight source card data for UI rendering."""

    kind: Literal["dataset", "parameter"]
    path: str
    attr_key: str | None
    title: str
    subtitle: str
    shape_text: str | None
    dtype_text: str | None
    value_kind: str | None
    value_count: int | None
    value_lines: list[str]
    value_summary: str | None


@dataclass(frozen=True, slots=True)
class ParameterGroupItemData:
    """One parameter row inside a path-based group."""

    path: str
    attr_key: str
    source_kind: Literal["parameter"]
    summary_text: str


@dataclass(frozen=True, slots=True)
class ParameterAttrGroupData:
    """Grouped parameter rows sharing the same source path."""

    group_path: str
    count: int
    items: list[ParameterGroupItemData]


def build_source_card_data(
    file_path: str | Path,
    sources: Sequence[H5SelectableSource],
    inline_limit: int = 5,
    max_lines: int = 5,
    max_chars: int = 80,
) -> list[H5SourceCardData]:
    """Build card display data from H5 sources."""

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    results: list[H5SourceCardData] = []
    with h5py.File(path, "r") as h5_file:
        for source in sources:
            node = _open_node(h5_file, source.path)
            if source.kind == "dataset":
                shape_text, dtype_text = _dataset_meta(node)
                results.append(
                    H5SourceCardData(
                        kind="dataset",
                        path=source.path,
                        attr_key=None,
                        title=source.display_text,
                        subtitle=source.path,
                        shape_text=shape_text,
                        dtype_text=dtype_text,
                        value_kind=None,
                        value_count=None,
                        value_lines=[],
                        value_summary=None,
                    )
                )
                continue

            value = _read_parameter_value(node=node, attr_key=source.attr_key)
            value_kind = _value_kind(value)
            value_count = _value_count(value)
            value_lines, value_summary = _format_parameter(
                value=value,
                value_count=value_count,
                inline_limit=inline_limit,
                max_lines=max_lines,
                max_chars=max_chars,
            )
            results.append(
                H5SourceCardData(
                    kind="parameter",
                    path=source.path,
                    attr_key=source.attr_key,
                    title=source.display_text,
                    subtitle=f"{source.path}@{source.attr_key}",
                    shape_text=None,
                    dtype_text=None,
                    value_kind=value_kind,
                    value_count=value_count,
                    value_lines=value_lines,
                    value_summary=value_summary,
                )
            )

    return results


def _open_node(h5_file: h5py.File, path: str) -> h5py.Dataset | h5py.Group:
    if path in h5_file:
        node = h5_file[path]
    else:
        alias = path.lstrip("/")
        if alias not in h5_file:
            raise KeyError(f"Node not found: {path}")
        node = h5_file[alias]
    if not isinstance(node, (h5py.Dataset, h5py.Group)):
        raise KeyError(f"Unsupported node: {path}")
    return node


def _dataset_meta(node: h5py.Dataset | h5py.Group) -> tuple[str | None, str | None]:
    if not isinstance(node, h5py.Dataset):
        return None, None
    return str(tuple(node.shape)), str(node.dtype)


def _read_parameter_value(node: h5py.Dataset | h5py.Group, attr_key: str | None) -> Any:
    if attr_key is None:
        return "<missing attribute key>"
    if attr_key not in node.attrs:
        return "<attribute not found>"
    raw_value = node.attrs[attr_key]
    return _coerce_attr_value(raw_value)


def _coerce_attr_value(value: Any) -> Any:
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            return value.decode("utf-8", errors="replace")
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        if value.ndim == 0:
            return _coerce_attr_value(value.item())
        return [_coerce_attr_value(item) for item in value.tolist()]
    return value


def _value_kind(value: Any) -> str:
    if isinstance(value, dict):
        return "dict"
    if isinstance(value, (list, tuple)):
        return "list"
    if isinstance(value, (str, int, float, bool)):
        return "scalar"
    return "other"


def _value_count(value: Any) -> int:
    if isinstance(value, dict):
        return len(value)
    if isinstance(value, (list, tuple)):
        return len(value)
    return 1


def _format_parameter(
    value: Any,
    value_count: int,
    inline_limit: int,
    max_lines: int,
    max_chars: int,
) -> tuple[list[str], str | None]:
    if value_count <= inline_limit:
        lines = _value_to_lines(value=value, max_lines=max_lines, max_chars=max_chars)
        return lines, None

    preview_lines = _value_to_lines(value=value, max_lines=min(3, max_lines), max_chars=max_chars)
    return preview_lines, f"{value_count} items"


def _value_to_lines(value: Any, max_lines: int, max_chars: int) -> list[str]:
    if isinstance(value, dict):
        return _truncate_lines(
            (
                f"{_truncate_text(str(key), max_chars)}: "
                f"{_truncate_text(_safe_to_text(val), max_chars)}"
                for key, val in value.items()
            ),
            max_lines=max_lines,
        )
    if isinstance(value, (list, tuple)):
        return _truncate_lines(
            (_truncate_text(_safe_to_text(item), max_chars) for item in value),
            max_lines=max_lines,
        )
    return [_truncate_text(_safe_to_text(value), max_chars)]


def _safe_to_text(value: Any) -> str:
    try:
        return str(value)
    except Exception:
        return f"<{type(value).__name__}>"


def _truncate_text(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return f"{text[: max_chars - 3]}..."


def _truncate_lines(lines: Iterable[str], max_lines: int) -> list[str]:
    output: list[str] = []
    for line in lines:
        if len(output) >= max_lines:
            break
        output.append(line)
    return output



def build_parameter_path_groups(
    sources: Sequence[H5SourceCardData],
) -> list[ParameterAttrGroupData]:
    """Group parameter card data by source path for Viewer rendering."""

    grouped: dict[str, list[ParameterGroupItemData]] = defaultdict(list)
    for source in sources:
        if source.kind != "parameter" or not source.attr_key:
            continue

        grouped[source.path].append(
            ParameterGroupItemData(
                path=source.path,
                attr_key=source.attr_key,
                source_kind="parameter",
                summary_text=_build_parameter_summary_text(source),
            )
        )

    groups: list[ParameterAttrGroupData] = []
    for group_path in sorted(grouped):
        items = sorted(grouped[group_path], key=lambda item: item.attr_key)
        groups.append(
            ParameterAttrGroupData(
                group_path=group_path,
                count=len(items),
                items=items,
            )
        )

    return groups


def build_parameter_attr_groups(
    sources: Sequence[H5SourceCardData],
) -> list[ParameterAttrGroupData]:
    """Backward-compatible alias: now groups by source path."""

    return build_parameter_path_groups(sources)


def _build_parameter_summary_text(source: H5SourceCardData) -> str:
    if source.value_summary:
        return source.value_summary

    lines = [line.strip() for line in source.value_lines if line and line.strip()]
    if lines:
        return " · ".join(lines)

    return "-"
