---
id: T0173
owner: "@claude"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T11:06:10Z"
ended_at: "2026-12-05T11:10:34Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 1
review_requested_at: "2026-12-05T11:08:51Z"
reviewed_by: "@codex"
review_session: codex-20261205-506974
completion-commit: a3bd11dbe0459574141ece11a8ac79130781b304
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
- [x] **[Review]**    Obtain review approval of the finished work before completion.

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

- [2026-12-05] **[Review]**
  Round 1 approved by @codex: [Decided]** Approved.
  - Findings: [review-findings-1.md](T0173-rename-the-lint-markdown-json-output-keys-and/review-findings-1.md).

- [2026-12-05] **[Verify]**
  Corrected the outcome count after review: the change touched eight files and 120 lines.
  - Files touched: 8.
  - Lines touched: 120.

- [2026-12-05] **[Complete]**
  Task completed successfully.

