---
id: T0174
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: active
started_at: "2026-12-05T11:10:54Z"
ended_at: —
review: agent
preview: none
protocol: standard
review_status: pending
review_round: 1
review_requested_at: "2026-12-05T11:13:10Z"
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
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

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

