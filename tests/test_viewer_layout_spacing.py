from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QFrame, QSizePolicy, QVBoxLayout, QWidget
from qfluentwidgets import SettingCardGroup

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from py_h5_data_ui.pages.viewer_page import _configure_compact_setting_group


class ViewerLayoutSpacingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._app = QApplication.instance() or QApplication([])

    def test_compact_group_policy_is_non_expanding(self) -> None:
        group = SettingCardGroup("Datasets")
        _configure_compact_setting_group(group)

        policy = group.sizePolicy()
        self.assertEqual(policy.horizontalPolicy(), QSizePolicy.Policy.Preferred)
        self.assertEqual(policy.verticalPolicy(), QSizePolicy.Policy.Maximum)
        self.assertEqual(group.vBoxLayout.stretch(2), 0)

    def test_dataset_and_parameter_groups_stay_adjacent_in_tall_container(self) -> None:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        datasets = SettingCardGroup("Datasets")
        parameters = SettingCardGroup("Parameters")
        _configure_compact_setting_group(datasets)
        _configure_compact_setting_group(parameters)

        for _ in range(3):
            row = QFrame()
            row.setFixedHeight(88)
            datasets.addSettingCard(row)

        param_row = QFrame()
        param_row.setFixedHeight(72)
        parameters.addSettingCard(param_row)

        layout.addWidget(datasets)
        layout.addWidget(parameters)

        container.resize(420, 900)
        container.show()
        self._app.processEvents()

        gap = parameters.y() - (datasets.y() + datasets.height())
        self.assertLessEqual(gap, 8)

        container.close()


if __name__ == "__main__":
    unittest.main()
