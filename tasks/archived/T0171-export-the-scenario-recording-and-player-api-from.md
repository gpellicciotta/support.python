---
id: T0171
owner: "@claude"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-03T21:56:59Z"
ended_at: "2026-12-03T22:12:03Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 2
review_requested_at: "2026-12-03T22:09:12Z"
review_session: antigravity-20261203-592e05
reviewed_by: "@gemini"
completion-commit: 533654b5d98e179e386f7779dcc733591cf57252
---
# T0171: Export the scenario recording and player API from the package root and document it in a library tutorial

## Goals
Make the scenario recording and offline player functions public library API, re-exported from `support_python`.
Add `__all__` to `recording.py` and `player.py`, listing only their public names.
Add a library tutorial for recording scenarios and rendering players from Python, linked from `docs/index.md`.

## Task Execution Steps
- [x] **[Implement]** Write failing tests that the public recording and player names come from the package root.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Add module `__all__` lists and re-export the public names from the package root.
- [x] **[Verify]**    Run the affected tests and the integration scenario.
- [x] **[Doc]**       Write `docs/tutorials/scenario-recording.md` and link it from the index and tool reference.
- [x] **[Doc]**       Update CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-03] **[Verify]**
  Red then green on the new API tests; full devops check passed, including the slow suite.

- [2026-12-03] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 1 rejected by @gemini: The implementation meets the functional, testing, and documentation goals of T0171: `recording.py` and `player.py` expose exact `__all__` lists, `support_python` re-exports.
  - Findings: [review-findings-1.md](T0171-export-the-scenario-recording-and-player-api-from/review-findings-1.md).

- [2026-12-03] **[Review]**
  Fixed review round 1: bumped to 3.5.0-pre for the new API and corrected the validate_options tutorial text.

- [2026-12-03] **[Review]**
  Round 2 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 2 approved by @gemini: Approved.
  - Findings: [review-findings-2.md](T0171-export-the-scenario-recording-and-player-api-from/review-findings-2.md).

- [2026-12-03] **[Verify]**
  Recorded task outcomes.
  - Files touched: 6.
  - Lines touched: 18.
  - Reopenings: 0.

- [2026-12-03] **[Complete]**
  Task completed successfully.

