---
task: T0118
round: 1
verdict: rejected
blocking: 4
reviewer: "@claude"
reviewed_at: 2026-12-03T10:06:15Z
reviewed_commit: "a284b63"
base_commit: "7343596"
branch: task/T0118-add-an-offline-player-for-recordings-with-play
session: claude-20261203-6d5100
session_agent: claude-code
session_created_at: 2026-12-03T10:04:57Z
---
# Review Findings: Task T0118 (Round 1)

## Summary
Rejected: the player renders well and its tests pass, but four defects remain.
Web video stays frozen during Play, Step does not run, one exit code contradicts the spec, and the lint check fails.

Evidence the reviewer ran:
- `.venv/bin/python -m pytest tests/test_player.py`: 5 passed.
- `pytest -m slow tests/test_player.py` (Playwright): 1 passed.
- `ruff check src tests`: passed.
- `ruff format --check`: `tests/test_player.py` would be reformatted.
- `lint-markdown check --offline`: 7 issues, all in pre-existing `tests/fixtures/agent_digest/` and outside this branch.
- A Playwright probe ran a CLI step followed by a web step with a real WebM.
- `record-session render` ran against malformed and non-object JSON.
- Screenshots `player-light.png` and `player-dark.png` were inspected; both look correct.

## Defects
1. **Web video never plays during Play unless Play starts on a web step.**
   - Location: `src/support_python/player.py`, `play()` and the web branch of `render()`.
   - `play()` starts `videoEl` only when the active step is already `web`. `render()` seeks only while paused.
   - Probe: start at the CLI step and press Play. After 2 s the caption shows the web step, yet `video.paused` is `true` with `currentTime` 0.
   - The video also keeps running after playback leaves a web step.
   - This breaks the goal of showing "the video with step markers for web steps" during playback.
2. **Step jumps instead of running to the next step.**
   - Location: `src/support_python/player.py`, `jumpToStep`, called by `btn-step` and the `n`/`ArrowRight` keys.
   - The goal says "Step (run to the next step and pause)". The code pauses and jumps straight to the end of the next step.
   - As a result, Step skips terminal typing, REST progress, video motion, and gap waiting cards.
3. **Malformed JSON exits with code 2, but the spec documents code 1.**
   - Spec: `docs/specs/cli-spec.md` says "Exit code 1 indicates a file I/O or JSON parsing failure."
   - Code: `json.JSONDecodeError` subclasses `ValueError`, and `_render` in `tools/record_session.py` maps `ValueError` to 2.
   - Reproduced: `record-session render bad.json` (contents `{bad`) exited 2 and printed only the raw decoder message.
   - No test covers exit code 1 or invalid JSON.
4. **`python scripts/devops.py check` fails formatting.**
   - `ruff format --check` flags `tests/test_player.py` at lines 30 and 42 (escaped double quotes).
   - The project's lint step runs `ruff format --check .`, per `devops/projects.py:215`.
   - `validation-proof.md` shows only `ruff check`, so this failure went unreported.

Non-blocking observations:
- `Home` ("Jump to start") calls `jumpToStep(0)`, which lands at the end of step 1 (probe showed `1.0s / 3.0s`), not 0 s. Pressing Play from there skips step 1's playback.
- At step 1, `p`/`ArrowLeft` does nothing, but the Back button rewinds to 0 s. The two should behave the same.
- The REST request card shows only the step title and duration. The recording format has no method or URL, so this is a data limit. Document it or record the request line.
- `render_recording` fills placeholders with chained `str.replace`. A title containing `__RECORDING_JSON__` would get the JSON payload spliced into `<title>`. This is cosmetic and not an injection risk.

## Process Gaps
- `technical-spec.md` says the slow test "captures light and dark theme screenshots". It does not; the companion PNGs were made outside the test.
- No automated test covers embedded-video playback, Step behavior over time, or the `Home` and Back shortcuts.
- The size estimate (3 files, 80 lines) is far below the actual change (6 files, about 1,680 lines).
- The Verify step did not run the full `python scripts/devops.py check` gate the project requires.

## Required Rework
1. Keep the embedded video in sync during Play:
   - Start or seek the video when playback enters a web step, at `video_offset` plus elapsed time.
   - Pause it when playback leaves web steps.
   - Add a Playwright assertion with a real WebM.
2. Make Step play from the current position until the next step boundary, then pause, or until the end of that step if the task intends it. Add a test that observes intermediate playback.
3. Map JSON decode errors to exit code 1 with a contextual message, or change the spec. Add CLI tests for invalid JSON and missing files.
4. Run `python scripts/devops.py format` and confirm `python scripts/devops.py check` passes.
5. Make `Home` seek to 0 s, align the `p` key with the Back button at step 1, and correct the slow test or the spec on screenshot capture.
