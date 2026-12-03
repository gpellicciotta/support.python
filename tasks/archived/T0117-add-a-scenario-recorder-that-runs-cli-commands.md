---
id: T0117
owner: "@codex"
session: codex-20261203-ae66f4
needs: []
branch: task/T0117-add-a-scenario-recorder-that-runs-cli-commands
worktree: .plan/work/T0117-add-a-scenario-recorder-that-runs-cli-commands
status: completed
started_at: "2026-12-03T09:07:32Z"
ended_at: "2026-12-03T09:59:30Z"
review: agent
preview: none
protocol: standard
usage:
  worker: {turns: 2, duration_s: 704.1, input: 79524, output: 26363, cache_read: 3129856, cache_write: 0}
  review: {turns: 2, duration_s: 119.5, input: 91739, output: 6287, cache_read: 558408, cache_write: 0}
review_status: approved
review_round: 2
review_requested_at: "2026-12-03T09:58:30Z"
review_session: antigravity-20261203-d6d470
work_duration: 272.8
reviewed_by: "@gemini"
completion-commit: 7343596219db1060b437d305dcc0b6c019c06885
---
# T0117: Add a scenario recorder that runs CLI commands, REST calls and Playwright web steps for real and records them

## Goals
Add `support_python.recording` and a `record-session` tool. A scenario is a Markdown file of steps: a title, a one-line narration, then one command, one REST request, or one Playwright web action, and optional expectations (exit code, JSON field values). The recorder runs each step for real in a pseudo-terminal, an HTTP client or Playwright, keeps real timing, compresses waits above a threshold into a marked gap instead of faking speed, applies redaction rules (tokens, cookies, passwords, absolute paths, host names), fails on unmet expectations, and writes one JSON recording with steps, timestamps, outputs and, for web steps, a video with step offsets. Specify the scenario and recording formats in a spec first; tests first; cover each step kind with a unit test and an end-to-end test recording a tiny scenario.

## Task Execution Steps
- [x] **[Implement]** Implement required changes for T0117.
- [x] **[Verify]**    Verify implementation with automated test suites.
- [x] **[Doc]**       Update documentation and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-03] **[Implement]**
  Specified scenario syntax and planned unit coverage for PTY, HTTP, browser dispatch, and failures. The end-to-end test records a real subprocess, loopback HTTP response, and Chromium video. Confirmed the tests fail before implementation.

- [2026-12-03] **[Verify]**
  Verified 1,300 fast tests and a real Chromium end-to-end recording. Ruff, Markdown lint, source and wheel builds, and installed console smoke checks passed. Captured command output in validation-proof.md.

- [2026-12-03] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 1 rejected by @codex: [Decided]** Rejected round 1.
  - Findings: [review-findings-1.md](T0117-add-a-scenario-recorder-that-runs-cli-commands/review-findings-1.md).

- [2026-12-03] **[Verify]**
  Reproduced both review defects, repaired literal and path redaction, and verified masked Chromium footage by decoding a WebM frame. Recorded 1,301 fast tests, build, lint, and TF028 validation evidence.

- [2026-12-03] **[Review]**
  Round 2 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 2 approved by @gemini: [Decided]** Approved round 2.
  - Findings: [review-findings-2.md](T0117-add-a-scenario-recorder-that-runs-cli-commands/review-findings-2.md).

- [2026-12-03] **[Complete]**
  Task completed successfully.

