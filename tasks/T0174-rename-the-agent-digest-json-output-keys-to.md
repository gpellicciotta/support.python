---
id: T0174
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T11:10:54Z"
ended_at: "2026-12-05T11:15:29Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 1
review_requested_at: "2026-12-05T11:13:10Z"
reviewed_by: "@codex"
review_session: codex-20261205-428a4c
completion-commit: 5efd6c4b09045cb5f42fbd68cb259d18530d554e
---
# T0174: Rename the agent-digest JSON output keys to kebab-case

## Goals
Rename the `agent-digest` JSON keys `dry_run` and `max_bytes` to `dry-run` and `max-bytes`.
Cover both `generate --format json` and `check --format json`.
Write the tool reference examples with one key per line, as the documentation guidelines require.
Record the renames in `docs/migration-v4.md`, the JSON output spec, and CHANGELOG.md.

## Task Execution Steps
- [x] **[Implement]** Write failing tests for `dry-run` and `max-bytes` in `generate` and `check` JSON output.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Rename the keys in both JSON documents.
- [x] **[Verify]**    Run the affected tests and the integration scenario.
- [x] **[Doc]**       Update the JSON output spec, the tool reference, the migration guide, and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Verify]**
  Recorded task outcomes.
  - Files touched: 6.
  - Lines touched: 102.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 1 approved by @codex: [Decided]** Approved.
  - Findings: [review-findings-1.md](T0174-rename-the-agent-digest-json-output-keys-to/review-findings-1.md).

- [2026-12-05] **[Implement]**
  Renamed dry_run and max_bytes in both JSON documents after five new assertions failed as expected.

- [2026-12-05] **[Complete]**
  Task completed successfully.

