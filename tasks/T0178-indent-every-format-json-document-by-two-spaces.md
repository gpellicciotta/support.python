---
id: T0178
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T11:30:12Z"
ended_at: "2026-12-05T11:34:06Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 1
review_requested_at: "2026-12-05T11:33:20Z"
reviewed_by: "@codex"
review_session: codex-20261205-314bb5
completion-commit: 1cc994f084ee8a03fb6cd1a94ccd56109c988f29
---
# T0178: Indent every --format json document by two spaces, including lint-markdown, processes kill, and config output

## Goals
Make `CliLogger.emit_json` indent documents by two spaces by default, as the JSON Guidelines require for `--format json` output.
This covers `lint-markdown`, `processes kill`, and the `config` command group, which print compact JSON today.
Keep `indent=None` available for callers that need one compact document per line.
State the two-space indent in the JSON output spec's common rules.

## Task Execution Steps
- [x] **[Implement]** Write failing tests for the default indent and for indented tool output.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Change the `emit_json` default indent to two spaces.
- [x] **[Verify]**    Run the affected tests and the installed entry point scenario.
- [x] **[Doc]**       Update the JSON output spec, the logging tutorial, the migration guide, and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Implement]**
  Added tests for the default indent and indented entry point output; three failed as expected.

- [2026-12-05] **[Implement]**
  Changed the emit_json default indent to two spaces, keeping indent=None for compact lines.

- [2026-12-05] **[Doc]**
  Updated the JSON output spec, logging tutorial, migration guide, and CHANGELOG.

- [2026-12-05] **[Verify]**
  Recorded task outcomes after the full check passed.
  - Files touched: 7.
  - Lines touched: 30.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 1 approved by @codex: [Decided]** Approved.
  - Findings: [review-findings-1.md](T0178-indent-every-format-json-document-by-two-spaces/review-findings-1.md).

- [2026-12-05] **[Complete]**
  Task completed successfully.

