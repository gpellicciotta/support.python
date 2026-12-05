---
id: T0173
owner: ~
needs: [T0172]
branch: —
worktree: —
status: ready
started_at: —
ended_at: —
review: agent
preview: none
protocol: standard
---
# T0173: Rename the lint-markdown JSON output keys and rule scope values to kebab-case

## Goals
Rename the `lint-markdown` JSON keys to kebab-case: `files-checked`, `dry-run`, `rule-id`, and `rule-name`.
Show rule scopes in `rules` output as kebab-case, such as `code-fence`; plugins keep their Python `scope` values.
Make `LintIssue.to_dict` return the same kebab-case keys.
Record the renames in `docs/migration-v4.md` and the JSON output spec.

## Task Execution Steps
- [ ] **[Implement]** Write failing tests for kebab-case keys in `check`, `fix`, and `rules` JSON output.
- [ ] **[Verify]**    Run the new tests and record their expected failures.
- [ ] **[Implement]** Rename the keys in `LintIssue.to_dict` and the `lint-markdown` payloads, and convert scope values.
- [ ] **[Verify]**    Run the affected tests and the integration scenario.
- [ ] **[Doc]**       Update the JSON output spec, the tool reference, the migration guide, and CHANGELOG.md.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.
