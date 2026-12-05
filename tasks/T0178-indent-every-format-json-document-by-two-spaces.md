---
id: T0178
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: active
started_at: "2026-12-05T11:30:12Z"
ended_at: —
review: agent
preview: none
protocol: standard
review_status: pending
review_round: 1
review_requested_at: "2026-12-05T11:33:20Z"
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
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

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

