---
id: T0173
owner: "@claude"
needs: []
branch: —
worktree: —
status: active
started_at: "2026-12-05T11:06:10Z"
ended_at: —
review: agent
preview: none
protocol: standard
review_status: pending
review_round: 1
review_requested_at: "2026-12-05T11:08:51Z"
---
# T0173: Rename the lint-markdown JSON output keys and rule scope values to kebab-case

## Goals
Rename the `lint-markdown` JSON keys to kebab-case: `files-checked`, `dry-run`, `rule-id`, and `rule-name`.
Show rule scopes in `rules` output as kebab-case, such as `code-fence`; plugins keep their Python `scope` values.
Make `LintIssue.to_dict` return the same kebab-case keys.
Record the renames in `docs/migration-v4.md` and the JSON output spec.

## Task Execution Steps
- [x] **[Implement]** Write failing tests for kebab-case keys in `check`, `fix`, and `rules` JSON output.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Rename the keys in `LintIssue.to_dict` and the `lint-markdown` payloads, and convert scope values.
- [x] **[Verify]**    Run the affected tests and the integration scenario.
- [x] **[Doc]**       Update the JSON output spec, the tool reference, the migration guide, and CHANGELOG.md.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Verify]**
  Red then green on the renamed keys and scopes; full devops check passed.

- [2026-12-05] **[Verify]**
  Recorded task outcomes.
  - Files touched: 7.
  - Lines touched: 119.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

