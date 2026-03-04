# Repository Guidelines

## Project Structure & Module Organization
- Entry points: `main.py` (launch script) and `src/py_h5_data_ui/app.py`.
- Core package: `src/py_h5_data_ui/`.
- UI pages live in `src/py_h5_data_ui/pages/` (`home`, `viewer`, `preview`, `config`).
- Business logic belongs in `src/py_h5_data_ui/services/` and `src/py_h5_data_ui/controllers/`.
- Reusable UI pieces are in `src/py_h5_data_ui/widgets/`.
- Tests are in `tests/` using `unittest`.
- Planning/spec artifacts are in `plan/` and `spec/` (current docs may be under `spec/archive/...`).

## Build, Test, and Development Commands
- `uv sync`: install/update dependencies from `pyproject.toml` and `uv.lock`.
- `uv run python main.py`: start the desktop app.
- `uv run python -m unittest discover -s tests -v`: run full test suite.
- `uv run python -m unittest tests.test_preview_session_controller -v`: run one test module.
- Remote-mapped workflow: in SSH-mapped mode, send commands to the remote machine via `bash sshcmd.sh ...` instead of running heavy commands locally.

## Coding Style & Naming Conventions
- Python 3.13+, 4-space indentation, PEP 8-friendly formatting.
- Use type hints for public functions and controller/service interfaces.
- Naming: `snake_case` for modules/functions/variables, `PascalCase` for classes, `UPPER_SNAKE_CASE` for constants.
- Keep UI wiring in page classes; keep data parsing, H5 I/O, and state transitions in services/controllers.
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
- User settings are stored outside the repo (for example `~/.py_h5_data_ui/settings.json`).
- If working from an SSH-mapped workspace, prefer executing heavy commands on the remote host via SSH tasks.

## Windows SSH Command Templates
- Remote host alias in local SSH config: `v850s`.
- Remote project path: `D:\CODE\PY_PROJECT\PY_IOL\py_modules\PY_h5-data-ui`.
- Use Windows `cmd` style on remote: `cd /d D:\... && <command>`.
- Preferred helper script for this repository: `sshcmd.sh`.
- Quick checks:
  - `bash sshcmd.sh --ls`
  - `bash sshcmd.sh --status`
  - `bash sshcmd.sh --test`
  - `bash sshcmd.sh --run`
  - `bash sshcmd.sh "uv run python -m unittest tests.test_services -v"`
