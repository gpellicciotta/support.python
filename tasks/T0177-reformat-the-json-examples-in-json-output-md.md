---
id: T0177
owner: ~
needs: [T0173, T0174, T0175, T0176]
branch: —
worktree: —
status: ready
started_at: —
ended_at: —
review: agent
preview: none
protocol: standard
---
# T0177: Reformat the JSON examples in json-output.md and scenario-recording.md as the documentation guidelines require

## Goals
Write every example in `docs/specs/json-output.md` as a `jsonc` block with a two-space indent and one key per line.
Mark each optional key with a trailing `// optional` comment.
Add an example for every document that lacks one, such as `processes kill` and the `config` commands.
Check each example against the code that writes the document.

## Task Execution Steps
- [ ] **[Doc]**       Reformat the existing examples and mark their optional keys.
- [ ] **[Doc]**       Add the missing examples, checked against the code that writes each document.
- [ ] **[Verify]**    Lint the spec and parse every example after stripping its comments.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.
