---
id: T0170
owner: "@claude"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-03T21:41:42Z"
ended_at: "2026-12-03T21:56:07Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 2
review_requested_at: "2026-12-03T21:52:23Z"
review_session: antigravity-20261203-de5208
reviewed_by: "@gemini"
completion-commit: 0e8dfb918eeb495d7c1acf2dde46f1bf74320567
---
# T0170: Move the record-session reference from cli-spec.md to docs/tools and its JSON documents into json-output.md

## Goals
Document `record-session` in `docs/tools/record-session.md`, in the shape of the other five tool references.
Move its JSON results into `docs/specs/json-output.md` and count six tools there.
Delete `docs/specs/cli-spec.md` and point `docs/index.md` and `README.md` at the new page.
Keep `docs/specs/scenario-recording.md` as the scenario and recording format spec.
Completion check: `.venv/Scripts/lint-markdown check --offline` passes.
Size estimate: 4 files, 80 lines

### Declared Files
- docs/tools/record-session.md
- docs/specs/cli-spec.md
- docs/specs/json-output.md
- docs/index.md
- README.md
- CHANGELOG.md

## Task Execution Steps
- [x] **[Doc]**       Write `docs/tools/record-session.md` from `cli-spec.md` and the tool source.
- [x] **[Doc]**       Add `record-session` JSON documents to `json-output.md` and delete `cli-spec.md`.
- [x] **[Doc]**       Point `docs/index.md` and `README.md` at the new page and update CHANGELOG.md.
- [x] **[Verify]**    Run the offline Markdown linter and the link checks.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-03] **[Verify]**
  Linted the changed docs and exercised every documented exit path of record-session.

- [2026-12-03] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 1 rejected by @gemini: The task moves the `record-session` reference to `docs/tools/record-session.md`, adds its JSON output documents to `docs/specs/json-output.md`, removes `docs/specs/cli-spec.md` with no dangling.
  - Findings: [review-findings-1.md](T0170-move-the-record-session-reference-from-cli-spec/review-findings-1.md).

- [2026-12-03] **[Review]**
  Fixed both blocking findings and the optional type notation from review round 1.

- [2026-12-03] **[Review]**
  Round 2 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 2 approved by @gemini: Approved.
  - Findings: [review-findings-2.md](T0170-move-the-record-session-reference-from-cli-spec/review-findings-2.md).

- [2026-12-03] **[Verify]**
  Recorded task outcomes.
  - Files touched: 6.
  - Lines touched: 108.
  - Reopenings: 0.

- [2026-12-03] **[Complete]**
  Task completed successfully.

