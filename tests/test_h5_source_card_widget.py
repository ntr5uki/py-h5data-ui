from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from qfluentwidgets import CaptionLabel

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from py_h5_data_ui.services import H5SourceCardData
from py_h5_data_ui.widgets import H5SourceCard


class H5SourceCardWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._app = QApplication.instance() or QApplication([])

    def test_dataset_card_renders_shape_and_dtype_on_separate_lines(self) -> None:
        card = H5SourceCard(
            source_data=H5SourceCardData(
                kind="dataset",
                path="/OCT",
                attr_key=None,
                title="[D] /OCT",
                subtitle="/OCT",
                shape_text="(2, 3)",
                dtype_text="uint16",
                value_kind=None,
                value_count=None,
                value_lines=[],
                value_summary=None,
            )
        )

        caption_texts = [label.text() for label in card.findChildren(CaptionLabel)]
        self.assertIn("shape: (2, 3)", caption_texts)
        self.assertIn("dtype: uint16", caption_texts)
        self.assertNotIn("shape=(2, 3)  dtype=uint16", caption_texts)
        self.assertGreaterEqual(card.height(), 88)


if __name__ == "__main__":
    unittest.main()
