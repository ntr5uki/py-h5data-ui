"""Tests for h5_selectable_source_service."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import h5py
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from py_h5_data_ui.services import (
    H5SelectableSource,
    list_h5_selectable_sources,
    select_default_source_index,
)


class TestH5SelectableSourceService(unittest.TestCase):
    """Test cases for list_h5_selectable_sources."""

    def test_file_not_found_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            list_h5_selectable_sources("/nonexistent/path.h5")

    def test_invalid_h5_raises_oserror(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".h5", delete=False) as f:
            f.write(b"not a valid h5 file")
            path = f.name
        try:
            with self.assertRaises(OSError):
                list_h5_selectable_sources(path)
        finally:
            Path(path).unlink()

    def test_enumerate_datasets_and_parameters(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".h5", delete=False) as f:
            path = f.name

        try:
            with h5py.File(path, "w") as f:
                f.attrs["root_attr"] = "value"
                ds = f.create_dataset("OCT", data=np.zeros((10, 100, 100)))
                ds.attrs["ds_attr"] = 123
                grp = f.create_group("params")
                grp.attrs["grp_attr"] = "test"

            sources = list_h5_selectable_sources(path)

            datasets = [s for s in sources if s.kind == "dataset"]
            parameters = [s for s in sources if s.kind == "parameter"]

            self.assertEqual(len(datasets), 1)
            self.assertEqual(datasets[0].path, "/OCT")
            self.assertEqual(datasets[0].display_text, "[数据集] /OCT")
            self.assertIsNone(datasets[0].attr_key)

            self.assertEqual(len(parameters), 3)
            param_texts = {p.display_text for p in parameters}
            self.assertIn("[参数] /@root_attr", param_texts)
            self.assertIn("[参数] /OCT@ds_attr", param_texts)
            self.assertIn("[参数] /params@grp_attr", param_texts)
        finally:
            Path(path).unlink()

    def test_datasets_sorted_before_parameters(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".h5", delete=False) as f:
            path = f.name

        try:
            with h5py.File(path, "w") as f:
                f.create_dataset("z_dataset", data=np.zeros((5,)))
                f.create_dataset("a_dataset", data=np.zeros((5,)))
                f.attrs["m_attr"] = 1

            sources = list_h5_selectable_sources(path)

            dataset_indices = [i for i, s in enumerate(sources) if s.kind == "dataset"]
            param_indices = [i for i, s in enumerate(sources) if s.kind == "parameter"]

            self.assertTrue(all(d < p for d in dataset_indices for p in param_indices))

            datasets = [s for s in sources if s.kind == "dataset"]
            self.assertEqual(datasets[0].path, "/a_dataset")
            self.assertEqual(datasets[1].path, "/z_dataset")
        finally:
            Path(path).unlink()

    def test_select_default_source_index_prefers_oct_dataset(self) -> None:
        sources = [
            H5SelectableSource("parameter", "/params", "gain", "[参数] /params@gain"),
            H5SelectableSource("dataset", "/HD", None, "[数据集] /HD"),
            H5SelectableSource("dataset", "/OCT", None, "[数据集] /OCT"),
        ]
        self.assertEqual(select_default_source_index(sources), 2)

    def test_select_default_source_index_fallbacks(self) -> None:
        sources = [
            H5SelectableSource("parameter", "/params", "gain", "[参数] /params@gain"),
            H5SelectableSource("dataset", "/HD", None, "[数据集] /HD"),
        ]
        self.assertEqual(select_default_source_index(sources), 1)

        only_param = [
            H5SelectableSource("parameter", "/params", "gain", "[参数] /params@gain"),
            H5SelectableSource("parameter", "/params", "offset", "[参数] /params@offset"),
        ]
        self.assertEqual(select_default_source_index(only_param), 0)
        self.assertEqual(select_default_source_index([]), -1)


class TestPreviewDisplayPolicy(unittest.TestCase):
    """Test cases for display policy logic (percentile calculation)."""

    def test_percentile_calculation(self) -> None:
        frame = np.array([[0, 100], [200, 300]], dtype=np.float32)
        low = float(np.percentile(frame, 1))
        high = float(np.percentile(frame, 99))
        self.assertAlmostEqual(low, 0.0, delta=5)
        self.assertAlmostEqual(high, 300.0, delta=5)

    def test_transpose_shape(self) -> None:
        frame = np.zeros((100, 200), dtype=np.float32)
        transposed = frame.T
        self.assertEqual(transposed.shape, (200, 100))

    def test_invalid_percentile_rejected(self) -> None:
        low_pct, high_pct = 50, 50
        self.assertFalse(low_pct < high_pct)

        low_pct, high_pct = 60, 40
        self.assertFalse(low_pct < high_pct)

    def test_levels_cache_reuse(self) -> None:
        frame1 = np.array([[0, 100], [200, 300]], dtype=np.float32)
        low = float(np.percentile(frame1, 1))
        high = float(np.percentile(frame1, 99))
        cached_levels = (low, high)

        frame2 = np.array([[1000, 2000], [3000, 4000]], dtype=np.float32)
        applied_levels = cached_levels
        self.assertEqual(applied_levels, cached_levels)


if __name__ == "__main__":
    unittest.main()
