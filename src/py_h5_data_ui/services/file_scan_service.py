from __future__ import annotations

from pathlib import Path


def scan_h5_files(root_path: str | Path, recursive: bool = False) -> list[Path]:
    """Scan h5 files under a folder path."""

    base = Path(root_path).expanduser()
    if not base.exists():
        raise FileNotFoundError(f"Path does not exist: {base}")
    if not base.is_dir():
        raise NotADirectoryError(f"Path is not a folder: {base}")

    iterator = base.rglob("*") if recursive else base.glob("*")
    files = [path for path in iterator if path.is_file() and path.suffix.lower() == ".h5"]
    files.sort(key=lambda path: str(path).lower())
    return files

