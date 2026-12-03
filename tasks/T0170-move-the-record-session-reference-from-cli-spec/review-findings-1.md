---
task: T0170
round: 1
verdict: rejected
blocking: 2
reviewer: "@gemini"
reviewed_at: 2026-12-03T21:50:29Z
reviewed_commit: "0e8dfb9"
base_commit: "0e8dfb9"
branch: main
session: antigravity-20261203-f58511
session_agent: antigravity
session_created_at: 2026-12-03T21:44:28Z
---
# Review Findings: Task T0170 (Round 1)

## Summary
The task moves the `record-session` reference to `docs/tools/record-session.md`, adds its JSON output documents to `docs/specs/json-output.md`, removes `docs/specs/cli-spec.md` with no dangling links, keeps `docs/specs/scenario-recording.md`, and updates `docs/index.md`, `README.md`, and `CHANGELOG.md`.
All 37 non-fixture Markdown files pass `.venv/Scripts/lint-markdown check --offline --exclude "tests/fixtures/**"` and the recording, player, and console-script tests pass (`17 passed, 5 skipped`).
Rejected for two small but concrete documentation inaccuracies in the newly written/updated files: an incorrect constraint on `--output` in `docs/tools/record-session.md` and an incomplete tool list under `## config Command Group` in `docs/specs/json-output.md`.

## Defects
1. **[Blocking] Incorrect `--output` path constraint in `docs/tools/record-session.md` (line 23).**
   Line 23 states: ``--output RECORDING` names the JSON recording. Its parent directory must exist and differ from `SCENARIO`.``
   Grammatically, "Its parent directory" is the subject of both clauses, which claims the parent directory of `RECORDING` must differ from `SCENARIO`.
   In `src/support_python/recording.py` (`validate_options`, lines 532-537), `RECORDING` itself must differ from `SCENARIO`, while `RECORDING`'s parent directory must exist (placing `RECORDING` in the same directory as `SCENARIO` is valid).

2. **[Blocking] `record-session` omitted from `## config Command Group` in `docs/specs/json-output.md` (line 287).**
   Line 3 now counts six tools, and lines 286-287 partition them into tools with and without `config`:
   `agent-files`, `lint-markdown`, and `git-repository-backup` share `config`, while line 287 still says only `processes` and `agent-digest` have no `config` command (3 + 2 = 5 tools).
   `src/support_python/tools/record_session.py` has no `config` action, so `record-session` must be listed alongside `processes` and `agent-digest`.

3. **[Non-blocking] Array type notation inconsistency in `docs/specs/json-output.md` (line 264).**
   The `steps` field uses `array of strings`, whereas every other table in `docs/specs/json-output.md` uses `array[string]` or `array[object]` (for example, line 78 uses `array[string]`).

## Process Gaps
- `Declared Files` in the task file omits `docs/tools/record-session.md` (added) and `docs/specs/cli-spec.md` (deleted), though both are named in `Goals`.
- Running `.venv/Scripts/lint-markdown check --offline` without exclusions fails on 7 pre-existing broken links in the frozen `tests/fixtures/agent_digest/` fixture directory; linting all 37 non-fixture Markdown files (`--exclude "tests/fixtures/**"`) and all modified docs passes cleanly.

## Required Rework
1. In `docs/tools/record-session.md` line 23, clarify that `RECORDING` itself (not its parent directory) must differ from `SCENARIO`—for example: ``- `--output RECORDING` names the JSON recording. It must differ from `SCENARIO`, and its parent directory must exist.``
2. In `docs/specs/json-output.md` line 287, include `record-session` among the tools without a `config` command: `` `processes`, `agent-digest`, and `record-session` have no `config` command. ``
3. (Optional polish) In `docs/specs/json-output.md` line 264, change `array of strings` to `array[string]` (re-aligning the table columns) to match the rest of the specification.
4. Re-run `.venv/Scripts/lint-markdown check --offline docs README.md CHANGELOG.md` after applying the fixes.
