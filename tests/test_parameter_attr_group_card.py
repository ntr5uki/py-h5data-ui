from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from py_h5_data_ui.services import ParameterAttrGroupData, ParameterGroupItemData
from py_h5_data_ui.widgets import ParameterAttrGroupCard


class ParameterAttrGroupCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._app = QApplication.instance() or QApplication([])

    def _build_group_card(self) -> ParameterAttrGroupCard:
        group_data = ParameterAttrGroupData(
            group_path="/Parameters/ScanParameters",
            count=2,
            items=[
                ParameterGroupItemData(
                    path="/Parameters/ModeA",
                    attr_key="ScanMode",
                    source_kind="parameter",
                    summary_text="Fast",
                ),
                ParameterGroupItemData(
                    path="/Parameters/ModeB",
                    attr_key="ScanMode",
                    source_kind="parameter",
                    summary_text="Slow",
                ),
            ],
        )
        return ParameterAttrGroupCard(group_data)

    def test_card_is_collapsed_by_default(self) -> None:
        card = self._build_group_card()
        self.assertFalse(card.isExpand)
        self.assertEqual(len(card._rows), 2)

    def test_set_selected_item_expands_and_marks_only_matching_row(self) -> None:
        card = self._build_group_card()

        matched = card.set_selected_item("/Parameters/ModeB", "ScanMode")

        self.assertTrue(matched)
        self.assertTrue(card.isExpand)
        self.assertFalse(card._rows[0]._selected)
        self.assertTrue(card._rows[1]._selected)

    def test_clear_selection_keeps_all_rows_unselected(self) -> None:
        card = self._build_group_card()
        card.set_selected_item("/Parameters/ModeA", "ScanMode")

        card.clear_selection()

        self.assertFalse(card._rows[0]._selected)
        self.assertFalse(card._rows[1]._selected)

    def test_open_signal_emits_path_kind_and_attr_key(self) -> None:
        card = self._build_group_card()
        captured: list[tuple[str, str, str]] = []
        card.sig_open_source.connect(lambda path, kind, attr: captured.append((path, kind, attr)))

        card._rows[0]._emit_open()

        self.assertEqual(
            captured,
            [("/Parameters/ModeA", "parameter", "ScanMode")],
        )
        self.assertTrue(card.isExpand)
        self.assertTrue(card._rows[0]._selected)
        self.assertFalse(card._rows[1]._selected)


if __name__ == "__main__":
    unittest.main()
