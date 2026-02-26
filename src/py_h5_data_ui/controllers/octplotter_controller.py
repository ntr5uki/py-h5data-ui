from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np


class OctPlotterController:
    """Manage ImagePlotter lifecycle and page switching."""

    def __init__(self) -> None:
        self._plotter: Any | None = None
        self._volume: np.ndarray | None = None
        self._current_page: int = 0
        self._image_plotter_cls: type | None = None
        self._availability_error: str | None = None
        self._resolve_plotter_class()

    def _resolve_plotter_class(self) -> None:
        try:
            from octploter import ImagePlotter
        except ModuleNotFoundError as exc:
            if exc.name and exc.name != "octploter":
                self._availability_error = (
                    f"octploter dependency is missing: {exc.name}. "
                    "Please install octploter runtime dependencies."
                )
                self._image_plotter_cls = None
                return
            # Local dev fallback when octploter is available as sibling project.
            project_root = Path(__file__).resolve().parents[3]
            fallback_src = project_root.parent / "PY_fftploter" / "src"
            if fallback_src.exists() and str(fallback_src) not in sys.path:
                sys.path.append(str(fallback_src))
            try:
                from octploter import ImagePlotter
            except ModuleNotFoundError as exc:
                if exc.name and exc.name != "octploter":
                    self._availability_error = (
                        f"octploter dependency is missing: {exc.name}. "
                        "Please install octploter runtime dependencies."
                    )
                else:
                    self._availability_error = (
                        "octploter is not installed. Please install package "
                        "'octploter' from your internal gitea repository."
                    )
                self._image_plotter_cls = None
                return
            except Exception as exc:
                self._availability_error = f"Failed to import octploter: {exc}"
                self._image_plotter_cls = None
                return
        except Exception as exc:
            self._availability_error = f"Failed to import octploter: {exc}"
            self._image_plotter_cls = None
            return

        self._image_plotter_cls = ImagePlotter
        self._availability_error = None

    @property
    def current_page(self) -> int:
        return self._current_page

    @property
    def frame_count(self) -> int:
        if self._volume is None:
            return 0
        return int(self._volume.shape[0])

    def is_available(self) -> bool:
        return self._image_plotter_cls is not None

    def availability_error(self) -> str | None:
        return self._availability_error

    def set_volume(self, volume: np.ndarray) -> None:
        if volume.ndim != 3:
            raise ValueError("Volume must have shape [frames, height, width].")
        if volume.shape[0] <= 0:
            raise ValueError("Volume has no frames.")

        self._volume = volume
        self._current_page = 0

    def set_page(self, page: int) -> None:
        if self._volume is None:
            return
        max_index = self._volume.shape[0] - 1
        self._current_page = max(0, min(int(page), max_index))

    def current_frame(self) -> np.ndarray | None:
        if self._volume is None:
            return None
        return self._volume[self._current_page]

    def show(self, title: str = "H5 Image Viewer") -> None:
        if not self.is_available():
            raise RuntimeError(self._availability_error or "octploter unavailable.")
        if self._volume is None:
            raise RuntimeError("No volume is loaded.")

        if self._plotter is None:
            self._plotter = self._image_plotter_cls(  # type: ignore[misc]
                getDataFn=self.current_frame,
                isRunningFn=lambda: True,
                title=title,
            )

        self._plotter.showWindow()
        self._plotter.update()

    def refresh(self) -> None:
        if self._plotter is None:
            return
        self._plotter.showWindow()
        self._plotter.update()
