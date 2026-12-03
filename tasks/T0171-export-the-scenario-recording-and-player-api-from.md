---
id: T0171
owner: ~
needs: [T0170]
branch: —
worktree: —
status: ready
started_at: —
ended_at: —
review: agent
preview: none
protocol: standard
---
# T0171: Export the scenario recording and player API from the package root and document it in a library tutorial

## Goals
Make the scenario recording and offline player functions public library API, re-exported from `support_python`.
Add `__all__` to `recording.py` and `player.py`, listing only their public names.
Add a library tutorial for recording scenarios and rendering players from Python, linked from `docs/index.md`.

## Task Execution Steps
- [ ] **[Implement]** Write failing tests that the public recording and player names come from the package root.
- [ ] **[Verify]**    Run the new tests and record their expected failures.
- [ ] **[Implement]** Add module `__all__` lists and re-export the public names from the package root.
- [ ] **[Verify]**    Run the affected tests and the integration scenario.
- [ ] **[Doc]**       Write `docs/tutorials/scenario-recording.md` and link it from the index and tool reference.
- [ ] **[Doc]**       Update CHANGELOG.md.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.
