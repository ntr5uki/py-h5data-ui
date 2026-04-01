from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_PRIMARY_DATASET = "/HD"
DEFAULT_FALLBACK_DATASET = "/OCT"
_SETTINGS_FILE = Path.home() / ".oct_h5_ctrlui" / "settings.json"
_LEGACY_SETTINGS_FILE_V2 = Path.home() / ".py850_ctrlui" / "settings.json"
_LEGACY_SETTINGS_FILE = Path.home() / ".py_h5_data_ui" / "settings.json"


@dataclass(slots=True)
class UISettings:
    """Application-level user settings."""

    thumbnail_primary_dataset: str = DEFAULT_PRIMARY_DATASET
    thumbnail_fallback_dataset: str = DEFAULT_FALLBACK_DATASET


def normalize_dataset_path(path: str | None, default: str) -> str:
    """Normalize dataset path to H5 absolute style."""

    text = (path or "").strip()
    if not text:
        return default
    if not text.startswith("/"):
        text = f"/{text}"
    return text


def _to_dict(settings: UISettings) -> dict[str, str]:
    return {
        "thumbnail_primary_dataset": normalize_dataset_path(
            settings.thumbnail_primary_dataset, DEFAULT_PRIMARY_DATASET
        ),
        "thumbnail_fallback_dataset": normalize_dataset_path(
            settings.thumbnail_fallback_dataset, DEFAULT_FALLBACK_DATASET
        ),
    }


def load_settings() -> UISettings:
    """Load settings from user home. Return defaults if missing or invalid."""

    target_file = _SETTINGS_FILE
    if not target_file.exists():
        if _LEGACY_SETTINGS_FILE_V2.exists():
            target_file = _LEGACY_SETTINGS_FILE_V2
        else:
            target_file = _LEGACY_SETTINGS_FILE
    if not target_file.exists():
        return UISettings()

    try:
        payload = json.loads(target_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return UISettings()

    return UISettings(
        thumbnail_primary_dataset=normalize_dataset_path(
            payload.get("thumbnail_primary_dataset"), DEFAULT_PRIMARY_DATASET
        ),
        thumbnail_fallback_dataset=normalize_dataset_path(
            payload.get("thumbnail_fallback_dataset"), DEFAULT_FALLBACK_DATASET
        ),
    )


def save_settings(settings: UISettings) -> None:
    """Persist settings to user home."""

    _SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    _SETTINGS_FILE.write_text(
        json.dumps(_to_dict(settings), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
