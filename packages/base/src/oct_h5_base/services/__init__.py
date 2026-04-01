"""Service layer for file scan and H5 preview utilities."""

from .file_scan_service import scan_h5_files
from .h5_meta_service import ParameterGroup, read_mode_info, read_parameter_group
from .h5_preview_service import DEFAULT_VIEWER_DATASET, load_viewer_volume
from .h5_selectable_source_service import (
    H5SelectableSource,
    list_h5_selectable_sources,
    select_default_source_index,
)
from .h5_source_card_service import (
    H5SourceCardData,
    ParameterAttrGroupData,
    ParameterGroupItemData,
    build_parameter_attr_groups,
    build_parameter_path_groups,
    build_source_card_data,
)
from .settings_service import (
    DEFAULT_FALLBACK_DATASET,
    DEFAULT_PRIMARY_DATASET,
    UISettings,
    load_settings,
    normalize_dataset_path,
    save_settings,
)

__all__ = [
    "DEFAULT_FALLBACK_DATASET",
    "DEFAULT_PRIMARY_DATASET",
    "DEFAULT_VIEWER_DATASET",
    "H5SelectableSource",
    "H5SourceCardData",
    "ParameterAttrGroupData",
    "ParameterGroup",
    "ParameterGroupItemData",
    "UISettings",
    "build_parameter_attr_groups",
    "build_parameter_path_groups",
    "build_source_card_data",
    "list_h5_selectable_sources",
    "load_settings",
    "load_viewer_volume",
    "normalize_dataset_path",
    "read_mode_info",
    "read_parameter_group",
    "save_settings",
    "scan_h5_files",
    "select_default_source_index",
]
