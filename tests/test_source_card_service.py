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

from py_h5_data_ui.services import H5SelectableSource, build_source_card_data


class SourceCardServiceTests(unittest.TestCase):
    def test_parameter_value_within_threshold_is_expanded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "sample.h5"
            with h5py.File(file_path, "w") as h5_file:
                params = h5_file.create_group("params")
                params.attrs["gain_list"] = np.array([1, 2, 3, 4, 5])

            sources = [
                H5SelectableSource(
                    kind="parameter",
                    path="/params",
                    attr_key="gain_list",
                    display_text="[P] /params@gain_list",
                )
            ]
            cards = build_source_card_data(file_path, sources)
            self.assertEqual(len(cards), 1)
            card = cards[0]
            self.assertEqual(card.kind, "parameter")
            self.assertEqual(card.value_count, 5)
            self.assertIsNone(card.value_summary)
            self.assertEqual(card.value_lines, ["1", "2", "3", "4", "5"])

    def test_parameter_value_over_threshold_has_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "sample.h5"
            with h5py.File(file_path, "w") as h5_file:
                params = h5_file.create_group("params")
                params.attrs["offsets"] = np.array([1, 2, 3, 4, 5, 6])

            sources = [
                H5SelectableSource(
                    kind="parameter",
                    path="/params",
                    attr_key="offsets",
                    display_text="[P] /params@offsets",
                )
            ]
            cards = build_source_card_data(file_path, sources)
            card = cards[0]
            self.assertEqual(card.value_count, 6)
            self.assertEqual(card.value_summary, "6 items")
            self.assertEqual(card.value_lines, ["1", "2", "3"])

    def test_dataset_card_contains_shape_and_dtype(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "sample.h5"
            with h5py.File(file_path, "w") as h5_file:
                h5_file.create_dataset("OCT", data=np.zeros((4, 3, 2), dtype=np.uint16))

            sources = [
                H5SelectableSource(
                    kind="dataset",
                    path="/OCT",
                    attr_key=None,
                    display_text="[D] /OCT",
                )
            ]
            cards = build_source_card_data(file_path, sources)
            self.assertEqual(len(cards), 1)
            card = cards[0]
            self.assertEqual(card.kind, "dataset")
            self.assertEqual(card.shape_text, "(4, 3, 2)")
            self.assertEqual(card.dtype_text, "uint16")
            self.assertEqual(card.value_lines, [])
            self.assertIsNone(card.value_summary)


if __name__ == "__main__":
    unittest.main()

