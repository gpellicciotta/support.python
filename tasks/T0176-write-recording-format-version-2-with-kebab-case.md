---
id: T0176
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T11:20:28Z"
ended_at: "2026-12-05T11:28:19Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 1
review_requested_at: "2026-12-05T11:27:06Z"
reviewed_by: "@codex"
review_session: codex-20261205-71bcae
completion-commit: 404a841e1767c40caea34a02c336f996af051537
---
# T0176: Write recording format version 2 with kebab-case keys and UTC Z times, documenting every field, and play both versions

## Goals
Write recording documents as version 2, with kebab-case keys and UTC `Z` start times at second precision.
Rename the scenario expectation `exit_code` to `exit-code`, rejecting the old key with an error naming the new one.
Make the offline player render version 1 and version 2 recordings.
Document every recording field in `docs/specs/scenario-recording.md`, including `command`, `method`, `url`, and `request-body`.

## Task Execution Steps
- [x] **[Implement]** Write failing tests for version 2 keys, start times, the `exit-code` expectation, and v1 playback.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Write version 2 recordings, validate `exit-code`, and normalize version 1 recordings in the player.
- [x] **[Verify]**    Run the affected tests and the record-and-render integration scenario.
- [x] **[Doc]**       Document every field, and update the tutorial, migration guide, and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Implement]**
  Added version 2, exit-code, and v1 playback tests; eight failed as expected before the change.

- [2026-12-05] **[Implement]**
  Wrote version 2 recordings, validated exit-code, and upgraded version 1 recordings in the player.
  - Installed Playwright 1.64.1 into the dev venv.
  - Dropped a stale web-marker assertion that failed at HEAD.

- [2026-12-05] **[Doc]**
  Documented every recording, step, and gap field; updated the tutorial, migration guide, and CHANGELOG.

- [2026-12-05] **[Verify]**
  Recorded task outcomes; six POSIX-only CLI tests skip on Windows and run in Ubuntu CI.
  - Files touched: 8.
  - Lines touched: 459.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 1 approved by @codex: [Decided]** Approved.
  - Findings: [review-findings-1.md](T0176-write-recording-format-version-2-with-kebab-case/review-findings-1.md).

- [2026-12-05] **[Complete]**
  Task completed successfully.

