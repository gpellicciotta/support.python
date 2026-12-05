---
id: T0177
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: active
started_at: "2026-12-05T11:28:29Z"
ended_at: —
review: agent
preview: none
protocol: standard
review_status: pending
review_round: 1
review_requested_at: "2026-12-05T11:29:16Z"
---
# T0177: Reformat the JSON examples in json-output.md and scenario-recording.md as the documentation guidelines require

## Goals
Write every example in `docs/specs/json-output.md` as a `jsonc` block with a two-space indent and one key per line.
Mark each optional key with a trailing `// optional` comment.
Add an example for every document that lacks one, such as `processes kill` and the `config` commands.
Check each example against the code that writes the document.

## Task Execution Steps
- [x] **[Doc]**       Reformat the existing examples and mark their optional keys.
- [x] **[Doc]**       Add the missing examples, checked against the code that writes each document.
- [x] **[Verify]**    Lint the spec and parse every example after stripping its comments.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Doc]**
  Reformatted the seven existing examples and added twelve, checked against the payload code and real config output.

- [2026-12-05] **[Verify]**
  Linted the spec and parsed all examples after stripping comments.
  - Files touched: 2.
  - Lines touched: 292.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

