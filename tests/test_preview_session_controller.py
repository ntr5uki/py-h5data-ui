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

from py_h5_data_ui.controllers import PreviewSessionController


class PreviewSessionControllerTests(unittest.TestCase):
    def test_set_volume_with_3d_data_has_expected_page_count(self) -> None:
        controller = PreviewSessionController()
        volume = np.arange(24).reshape(3, 2, 4)

        normalized = controller.set_volume(volume)

        self.assertEqual(normalized.dtype, np.float32)
        self.assertEqual(normalized.shape, (3, 2, 4))
        self.assertEqual(controller.frame_count, 3)
        self.assertEqual(controller.current_page, 0)
        np.testing.assert_array_equal(controller.current_frame(), normalized[0])

    def test_set_page_clamps_out_of_range_values(self) -> None:
        controller = PreviewSessionController()
        controller.set_volume(np.arange(12).reshape(3, 2, 2))

        self.assertEqual(controller.set_page(-99), 0)
        self.assertEqual(controller.set_page(99), 2)
        self.assertEqual(controller.current_page, 2)

    def test_step_respects_boundaries(self) -> None:
        controller = PreviewSessionController()
        controller.set_volume(np.arange(8).reshape(2, 2, 2))

        self.assertEqual(controller.step(+1), 1)
        self.assertEqual(controller.step(+1), 1)
        self.assertEqual(controller.step(-5), 0)

    def test_set_volume_normalizes_2d_input_to_single_frame(self) -> None:
        controller = PreviewSessionController()
        image = np.arange(9).reshape(3, 3)

        normalized = controller.set_volume(image)

        self.assertEqual(normalized.shape, (1, 3, 3))
        self.assertEqual(controller.frame_count, 1)
        self.assertEqual(controller.max_page, 0)
        np.testing.assert_array_equal(controller.current_frame(), normalized[0])

    def test_open_file_raises_for_missing_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "sample.h5"
            with h5py.File(file_path, "w") as h5_file:
                h5_file.create_dataset("OTHER", data=np.arange(4).reshape(2, 2))

            controller = PreviewSessionController()

            with self.assertRaises(KeyError):
                controller.open_file(file_path, dataset_path="/OCT")

            self.assertEqual(controller.current_file_path, str(file_path))
            self.assertFalse(controller.has_volume())
            self.assertEqual(controller.frame_count, 0)
            self.assertEqual(controller.current_page, 0)

    def test_reload_current_requires_opened_file(self) -> None:
        controller = PreviewSessionController()
        with self.assertRaises(RuntimeError):
            controller.reload_current()


if __name__ == "__main__":
    unittest.main()
