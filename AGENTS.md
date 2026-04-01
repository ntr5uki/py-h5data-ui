# Repository Guidelines

## Project Structure & Module Organization
- Entry point: `main.py` (launches demo app in `apps/testui`).
- Base package: `packages/base/src/oct_h5_base/` (services/controllers, no Qt dependency).
- UI package: `packages/ctrlui/src/oct_h5_ctrlui/` (`pages`, `widgets`, `main_window.py`, UI services).
- Demo app package: `apps/testui/src/oct_h5_testui/`.
- Tests are in `tests/` using `unittest`.
- Planning/spec artifacts are in `plan/` and `spec/` (current docs may be under `spec/archive/...`).

## Build, Test, and Development Commands
- `uv sync`: install/update dependencies from `pyproject.toml` and `uv.lock`.
- `uv run python main.py`: start the demo desktop app.
- `QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest discover -s tests -v`: run full test suite.
- `QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME='' uv run python -m unittest tests.test_preview_session_controller -v`: run one test module.

## Coding Style & Naming Conventions
- Python 3.13+, 4-space indentation, PEP 8-friendly formatting.
- Use type hints for public functions and controller/service interfaces.
- Naming: `snake_case` for modules/functions/variables, `PascalCase` for classes, `UPPER_SNAKE_CASE` for constants.
- Keep UI wiring in `oct_h5_ctrlui` page classes; keep data parsing, H5 I/O, and state transitions in `oct_h5_base`.
- Prefer small, focused functions and explicit error handling (`FileNotFoundError`, `KeyError`, `OSError`, `ValueError`).

## Testing Guidelines
- Framework: built-in `unittest`.
- Naming: files `tests/test_*.py`, methods `test_*`.
- Add/adjust tests for any behavior changes in services/controllers.
- For UI-heavy changes, move logic into testable non-UI units when possible, then add smoke notes in PR.

## Commit & Pull Request Guidelines
- Current history favors concise subject lines, often with `feat:` (Chinese or English is acceptable).
- Recommended format: `<type>: <summary>` (e.g., `feat: add preview source selector`).
- Keep each commit scoped to one logical change.
- PRs should include:
  - What changed and why.
  - Test evidence (commands run and key output summary).
  - Screenshots/GIFs for visible UI updates.
  - Related spec/plan path when applicable.

## Security & Configuration Tips
- Do not commit secrets or machine-specific credentials.
- User settings are stored outside the repo (for example `~/.oct_h5_ctrlui/settings.json`, with legacy fallback `~/.py850_ctrlui/settings.json` and `~/.py_h5_data_ui/settings.json`).
