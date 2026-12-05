---
id: T0119
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T14:23:37Z"
ended_at: "2026-12-05T14:29:32Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 2
review_requested_at: "2026-12-05T14:28:52Z"
review_session: codex-20261205-97fcca
reviewed_by: "@codex"
completion-commit: 03935ad7205b426be536c3589f054194ac003501
---
# T0119: Redact JSON bodies structurally in record-session, so redacted secrets stay quoted strings and bodies stay valid JSON

## Goals
A recorded REST response holding `"api-key": null` or an object under `"csrf-token"` became `"api-key": [redacted]`, which is invalid JSON.
The player then could not pretty-print it.
When a step's output, request body, or header value is a JSON object or array, redact it structurally and serialize it back.
Secret keys get the string `"[redacted]"`; other strings get the text rules; numbers, booleans, and nulls stay.
See [technical-spec.md](T0119-redact-json-bodies-structurally-in-record-session-so/technical-spec.md).

## Task Execution Steps
- [x] **[Implement]** Write failing tests for structural JSON redaction of outputs, request bodies, and header values.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Redact JSON objects and arrays structurally, falling back to the text rules for other text.
- [x] **[Verify]**    Run the affected tests and the installed record-session scenario.
- [x] **[Doc]**       Update the scenario recording spec and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Implement]**
  Wrote failing tests for structural JSON redaction of bodies, layout, plain text, and REST steps.
  - 6 failed, 10 passed with the source change stashed.

- [2026-12-05] **[Implement]**
  Added _redact_json and _redact_body and applied them to outputs, request bodies, and non-secret header values.

- [2026-12-05] **[Verify]**
  Ran python scripts/devops.py check: lint, format, fast and slow suites, and build pass.
  - 1340 fast and 204 slow tests passed.
  - Six POSIX terminal tests skip on Windows.

- [2026-12-05] **[Doc]**
  Described structural JSON redaction in the scenario recording spec and CHANGELOG.

- [2026-12-05] **[Verify]**
  Recorded task outcomes.
  - Files touched: 4.
  - Lines touched: 124.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 1 rejected by @codex: [Decided]** Reject: CR-only JSON line endings are not preserved.
  - Findings: [review-findings-1.md](T0119-redact-json-bodies-structurally-in-record-session-so/review-findings-1.md).

- [2026-12-05] **[Implement]**
  Addressed round 1: CR-only JSON keeps its multi-line layout and line endings, with a failing assertion first.

- [2026-12-05] **[Verify]**
  Reran python scripts/devops.py check after the rework; all stages pass.
  - 1340 fast and 204 slow tests passed.

- [2026-12-05] **[Review]**
  Round 2 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 2 approved by @codex: [Decided]** Approve.
  - Findings: [review-findings-2.md](T0119-redact-json-bodies-structurally-in-record-session-so/review-findings-2.md).

- [2026-12-05] **[Complete]**
  Task completed successfully.

