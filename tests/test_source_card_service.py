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
    H5SourceCardData,
    build_parameter_path_groups,
    build_source_card_data,
)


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
                    display_text="[参数] /params@gain_list",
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
                    display_text="[参数] /params@offsets",
                )
            ]
            cards = build_source_card_data(file_path, sources)
            card = cards[0]
            self.assertEqual(card.value_count, 6)
            self.assertEqual(card.value_summary, "6 项")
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
                    display_text="[数据集] /OCT",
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


class ParameterPathGroupServiceTests(unittest.TestCase):
    def test_groups_parameter_items_by_path_and_sorts_attr_keys(self) -> None:
        cards = [
            H5SourceCardData(
                kind="dataset",
                path="/OCT",
                attr_key=None,
                title="[数据集] /OCT",
                subtitle="/OCT",
                shape_text="(1, 2)",
                dtype_text="uint16",
                value_kind=None,
                value_count=None,
                value_lines=[],
                value_summary=None,
            ),
            H5SourceCardData(
                kind="parameter",
                path="/Parameters/ScanParameters",
                attr_key="trigFLevel",
                title="[参数] /Parameters/ScanParameters@trigFLevel",
                subtitle="/Parameters/ScanParameters@trigFLevel",
                shape_text=None,
                dtype_text=None,
                value_kind="scalar",
                value_count=1,
                value_lines=["Fast"],
                value_summary=None,
            ),
            H5SourceCardData(
                kind="parameter",
                path="/Parameters/ScanParameters",
                attr_key="adfreq",
                title="[参数] /Parameters/ScanParameters@adfreq",
                subtitle="/Parameters/ScanParameters@adfreq",
                shape_text=None,
                dtype_text=None,
                value_kind="scalar",
                value_count=1,
                value_lines=["Slow"],
                value_summary=None,
            ),
            H5SourceCardData(
                kind="parameter",
                path="/Parameters/System",
                attr_key="FrameRate",
                title="[参数] /Parameters/System@FrameRate",
                subtitle="/Parameters/System@FrameRate",
                shape_text=None,
                dtype_text=None,
                value_kind="scalar",
                value_count=1,
                value_lines=["120"],
                value_summary=None,
            ),
        ]

        groups = build_parameter_path_groups(cards)

        self.assertEqual(
            [group.group_path for group in groups],
            ["/Parameters/ScanParameters", "/Parameters/System"],
        )
        self.assertEqual(groups[0].count, 2)
        self.assertEqual([item.attr_key for item in groups[0].items], ["adfreq", "trigFLevel"])
        self.assertEqual(groups[1].count, 1)
        self.assertEqual([item.path for item in groups[0].items], ["/Parameters/ScanParameters"] * 2)

    def test_group_summary_prefers_value_summary(self) -> None:
        groups = build_parameter_path_groups([
            H5SourceCardData(
                kind="parameter",
                path="/params",
                attr_key="Offsets",
                title="[参数] /params@Offsets",
                subtitle="/params@Offsets",
                shape_text=None,
                dtype_text=None,
                value_kind="list",
                value_count=6,
                value_lines=["1", "2", "3"],
                value_summary="6 项",
            )
        ])

        self.assertEqual(groups[0].items[0].summary_text, "6 项")

    def test_group_summary_joins_value_lines(self) -> None:
        groups = build_parameter_path_groups([
            H5SourceCardData(
                kind="parameter",
                path="/params",
                attr_key="Gain",
                title="[参数] /params@Gain",
                subtitle="/params@Gain",
                shape_text=None,
                dtype_text=None,
                value_kind="list",
                value_count=3,
                value_lines=["1", "2", "3"],
                value_summary=None,
            )
        ])

        self.assertEqual(groups[0].items[0].summary_text, "1 · 2 · 3")

    def test_group_summary_falls_back_to_dash_for_empty_lines(self) -> None:
        groups = build_parameter_path_groups([
            H5SourceCardData(
                kind="parameter",
                path="/params",
                attr_key="Empty",
                title="[参数] /params@Empty",
                subtitle="/params@Empty",
                shape_text=None,
                dtype_text=None,
                value_kind="other",
                value_count=1,
                value_lines=[],
                value_summary=None,
            )
        ])

        self.assertEqual(groups[0].items[0].summary_text, "-")


if __name__ == "__main__":
    unittest.main()
