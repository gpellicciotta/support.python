---
task: T0171
round: 1
verdict: rejected
blocking: 1
reviewer: "@gemini"
reviewed_at: 2026-12-03T22:07:10Z
reviewed_commit: "533654b"
base_commit: "533654b"
branch: main
session: antigravity-20261203-cda83b
session_agent: antigravity
session_created_at: 2026-12-03T22:00:59Z
---
# Review Findings: Task T0171 (Round 1)

## Summary
The implementation meets the functional, testing, and documentation goals of T0171: `recording.py` and `player.py` expose exact `__all__` lists, `support_python` re-exports all seven public symbols without importing Playwright eagerly, `tests/test_recording_api.py` covers the unit and integration scenarios, and `docs/tutorials/scenario-recording.md` is accurate and linked from `docs/index.md` and `docs/tools/record-session.md`.

Verification run by reviewer:
- `python scripts/devops.py lint`: passed (`ruff check` and `ruff format --check` clean).
- `.venv/Scripts/lint-markdown.exe check --offline docs README.md CHANGELOG.md`: passed (all 35 files).
- `plan tasks validate .plan/tasks/T0171-export-the-scenario-recording-and-player-api-from.md`: passed.
- `.venv/Scripts/python.exe -m pytest tests/test_recording_api.py -m "not slow" -v`: 5 passed.
- `.venv/Scripts/python.exe -m pytest tests/test_recording.py tests/test_player.py -v`: 17 passed, 5 skipped (POSIX-only CLI tests on Windows).
- Note on loopback HTTP tests: `test_root_api_records_a_rest_scenario_and_renders_its_player` (along with pre-existing `test_httpd.py`, `test_capture.py`, and `test_devops_services.py` loopback tests) could not reach `127.0.0.1` inside this reviewer sandbox because the sandbox HTTP proxy rejects direct IP access with HTTP 400 (`Direct IP access is not allowed`). All 1,316 non-loopback fast tests passed, and `validation-proof.md` records the passing unproxied run of `test_recording_api.py` and `python scripts/devops.py check`.

Rejecting with 1 blocking defect: introducing new public library API exports on `support_python` requires a minor version bump from `3.4.4-pre` to `3.5.0-pre` in both `CHANGELOG.md` and `pyproject.toml`.

## Defects
1. **[Blocking] Missing minor version bump for new public library API (`CHANGELOG.md`, `pyproject.toml`):**
   - `change-management-guidelines` requires comparing each change against the newest finalized version (`v3.4.2`), bumping the minor version and resetting the patch when introducing new functionality unless the `-pre` version already exceeds the finalized version at that level, and renaming the `-pre` heading and every manifest version together in the same commit.
   - Exporting seven new public symbols (`ScenarioError`, `ScenarioStep`, `load_scenario`, `validate_options`, `record_scenario`, `render_recording`, `render_recording_file`) from the `support_python` package root adds new backward-compatible public API functionality, while `CHANGELOG.md` (`## v3.4.4-pre`) and `pyproject.toml` (`version = "3.4.4-pre"`) remain on `3.4.x`.
   - Both must be updated together to `3.5.0-pre` (`## v3.5.0-pre` in `CHANGELOG.md` and `version = "3.5.0-pre"` in `pyproject.toml`).

## Process Gaps
- **[Non-blocking]** In `docs/tutorials/scenario-recording.md` line 28, the sentence explaining `validate_options` is 22 words (2 words above the 20-word prose cap in General Guidelines); also note that missing parent directory / directory-target checks in `validate_options` raise `FileNotFoundError` / `IsADirectoryError` rather than `ScenarioError`.
- **[Non-blocking]** When updating `pyproject.toml` for the minor bump, add it to `### Declared Files` in `technical-spec.md` (or log the undeclared file in the Execution Log per sizing rules; the counted file total remains within the 8-file typical line).

## Required Rework
1. Bump the active pre-release version from `3.4.4-pre` to `3.5.0-pre` in both `CHANGELOG.md` (`## v3.5.0-pre`) and `pyproject.toml` (`version = "3.5.0-pre"`).
2. Account for `pyproject.toml` in `technical-spec.md` (`### Declared Files`) or the task Execution Log per the sizing rules, and re-run the affected verification checks (`lint-markdown`, `devops.py lint`, and tests) with updated evidence in `validation-proof.md`.
