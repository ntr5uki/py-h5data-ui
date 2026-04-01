from __future__ import annotations

import ast
import unittest
from pathlib import Path


def _scan_import_roots(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                roots.add(alias.name.split(".", 1)[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".", 1)[0])
    return roots


class LayeringBoundaryTests(unittest.TestCase):
    def test_base_has_no_ui_or_upper_layer_imports(self) -> None:
        base_root = (
            Path(__file__).resolve().parents[1]
            / "packages"
            / "base"
            / "src"
            / "oct_h5_base"
        )
        forbidden_roots = {
            "PySide6",
            "qfluentwidgets",
            "pyqtgraph",
            "oct_h5_ctrlui",
            "oct_h5_testui",
        }

        violations: list[str] = []
        for py_file in base_root.rglob("*.py"):
            imported_roots = _scan_import_roots(py_file)
            matched = sorted(imported_roots & forbidden_roots)
            if matched:
                rel = py_file.relative_to(base_root)
                violations.append(f"{rel}: {', '.join(matched)}")

        self.assertEqual(
            violations,
            [],
            "base 层发现不允许的依赖导入:\n" + "\n".join(violations),
        )

    def test_ctrlui_has_no_testui_imports(self) -> None:
        ctrlui_root = (
            Path(__file__).resolve().parents[1]
            / "packages"
            / "ctrlui"
            / "src"
            / "oct_h5_ctrlui"
        )
        violations: list[str] = []
        for py_file in ctrlui_root.rglob("*.py"):
            imported_roots = _scan_import_roots(py_file)
            if "oct_h5_testui" in imported_roots:
                rel = py_file.relative_to(ctrlui_root)
                violations.append(str(rel))

        self.assertEqual(
            violations,
            [],
            "ctrlui 层不应依赖 testui:\n" + "\n".join(violations),
        )


if __name__ == "__main__":
    unittest.main()
