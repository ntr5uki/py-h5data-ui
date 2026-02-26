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

from py_h5_data_ui.services import load_viewer_volume, read_mode_info, scan_h5_files


class ServiceTests(unittest.TestCase):
    def test_scan_h5_files_with_recursive_option(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            (root / "a.h5").write_bytes(b"")
            (root / "note.txt").write_text("x", encoding="utf-8")
            sub = root / "sub"
            sub.mkdir(parents=True, exist_ok=True)
            (sub / "b.H5").write_bytes(b"")

            flat = scan_h5_files(root, recursive=False)
            self.assertEqual([path.name for path in flat], ["a.h5"])

            recursive = scan_h5_files(root, recursive=True)
            self.assertEqual([path.name for path in recursive], ["a.h5", "b.H5"])

    def test_read_mode_info(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "meta.h5"
            with h5py.File(file_path, "w") as h5_file:
                params = h5_file.create_group("Parameters")
                mode = params.create_group("ModeParameters")
                mode.attrs["mode_name"] = "B-Scan"
                mode.attrs["Eye"] = 0

            mode_info = read_mode_info(file_path)
            self.assertEqual(mode_info.get("mode_name"), "B-Scan")
            self.assertEqual(mode_info.get("Eye"), 0)

    def test_load_viewer_volume_from_2d_and_3d_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "vol.h5"
            with h5py.File(file_path, "w") as h5_file:
                h5_file.create_dataset("OCT", data=np.arange(12).reshape(3, 2, 2))
                h5_file.create_dataset("HD", data=np.arange(9).reshape(3, 3))

            oct_volume = load_viewer_volume(file_path, "/OCT")
            self.assertEqual(oct_volume.shape, (3, 2, 2))
            self.assertEqual(oct_volume.dtype, np.float32)

            hd_volume = load_viewer_volume(file_path, "/HD")
            self.assertEqual(hd_volume.shape, (1, 3, 3))
            self.assertEqual(hd_volume.dtype, np.float32)

    def test_load_viewer_volume_missing_dataset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "empty.h5"
            with h5py.File(file_path, "w"):
                pass

            with self.assertRaises(KeyError):
                load_viewer_volume(file_path, "/OCT")


if __name__ == "__main__":
    unittest.main()

