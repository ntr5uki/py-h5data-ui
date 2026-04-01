from __future__ import annotations

import os
import unittest

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from qfluentwidgets import CaptionLabel

from oct_h5_base.services import H5SourceCardData
from oct_h5_ctrlui.widgets import H5SourceCard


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
                title="[数据集] /OCT",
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
        self.assertIn("形状：(2, 3)", caption_texts)
        self.assertIn("类型：uint16", caption_texts)
        self.assertNotIn("shape=(2, 3)  dtype=uint16", caption_texts)
        self.assertGreaterEqual(card.height(), 88)


if __name__ == "__main__":
    unittest.main()
