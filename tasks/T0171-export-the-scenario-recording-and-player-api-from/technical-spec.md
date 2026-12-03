## Technical Specifications

### Public API
- From `recording.py`: `ScenarioError`, `ScenarioStep`, `load_scenario`, `validate_options`, `record_scenario`.
- From `player.py`: `render_recording`, `render_recording_file`.
- Each module lists exactly these names in `__all__`; underscore helpers stay private.
- The package root imports and lists them in its `__all__`, like the `capture.py` names.
- Importing `support_python` must not import Playwright; `record_scenario` keeps importing it lazily for web steps.

### Tutorial
- `docs/tutorials/scenario-recording.md` shows validating, recording, and rendering from Python.
- It links `docs/specs/scenario-recording.md` for the scenario format instead of repeating it.
- `docs/index.md` lists it under Library Tutorials; `docs/tools/record-session.md` links it.

### Declared Files
- src/support_python/__init__.py
- src/support_python/recording.py
- src/support_python/player.py
- tests/test_recording_api.py
- docs/index.md
- docs/tutorials/scenario-recording.md
- CHANGELOG.md
- pyproject.toml
- docs/tools/record-session.md

### Tests
- Unit: every public recording and player name is importable from `support_python` and listed in the module and root `__all__`.
- Unit: no underscore helper of either module appears in any `__all__`.
- Integration: from the package root, record a CLI-free REST scenario against a local server and render its player.

Completion check: `python scripts/devops.py check` passes, and the integration test records and renders via root imports.

Size estimate: 7 files, 150 lines
