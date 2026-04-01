from __future__ import annotations

import json
from enum import Enum
from pathlib import Path
from typing import Any

import h5py


class ParameterGroup(str, Enum):
    """Supported groups under Parameters."""

    SCAN = "ScanParameters"
    MODE = "ModeParameters"


def _decode_attr(value: Any) -> Any:
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return value


def read_parameter_group(
    file_path: str | Path, group: ParameterGroup = ParameterGroup.MODE
) -> dict[str, Any]:
    """Read one parameter group from H5 Parameters."""

    file = Path(file_path)
    if not file.exists():
        return {}

    try:
        with h5py.File(file, "r") as h5_file:
            if "Parameters" not in h5_file:
                return {}
            parameters = h5_file["Parameters"]
            if group.value not in parameters:
                return {}
            target_group = parameters[group.value]
            return {key: _decode_attr(value) for key, value in target_group.attrs.items()}
    except OSError:
        return {}


def read_mode_info(file_path: str | Path) -> dict[str, Any]:
    """Shortcut for reading mode parameters."""

    return read_parameter_group(file_path, ParameterGroup.MODE)

