---
id: T0179
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T14:17:08Z"
ended_at: "2026-12-05T14:23:29Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 2
review_requested_at: "2026-12-05T14:22:48Z"
review_session: codex-20261205-fbe783
reviewed_by: "@codex"
completion-commit: aae01f1607ca9c62ff7bc5ce8c8bf9a127a2931b
---
# T0179: Omit missing executable, version, and skills-dir values from agent-files list JSON instead of placeholder strings

## Goals
Make `agent-files list --format json` omit values it cannot determine, as the JSON Guidelines require.
Drop `executable` and `version` when the tool is unavailable, `version` when `--version` yields nothing, and `skills-dir` when the tool has none.
Keep the `not found`, `unknown`, and `n/a` placeholders in the text table.
See [technical-spec.md](T0179-omit-missing-executable-version-and-skills-dir-values/technical-spec.md).

## Task Execution Steps
- [x] **[Implement]** Write failing tests for each omitted value and for the text table placeholders.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Omit the missing values in `collect_tools_info` and keep the placeholders in `print_tools`.
- [x] **[Verify]**    Run the affected tests and the installed entry point scenario.
- [x] **[Doc]**       Update the JSON output spec, the migration guide, and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Implement]**
  Wrote failing tests for each omitted list value, plus a text table placeholder guard.
  - 6 failed, 2 passed before the change.

- [2026-12-05] **[Implement]**
  Omitted unknown executable, version, and skills-dir values in collect_tools_info; print_tools fills placeholders.

- [2026-12-05] **[Verify]**
  Ran python scripts/devops.py check: lint, format, fast and slow suites, and build pass.
  - 1335 fast and 204 slow tests passed.

- [2026-12-05] **[Doc]**
  Updated the JSON output spec, migration guide, and CHANGELOG for the omitted values.

- [2026-12-05] **[Verify]**
  Recorded task outcomes.
  - Files touched: 5.
  - Lines touched: 186.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 1 rejected by @codex: The omission behavior works for missing commands, empty output, and exceptions.
  - Findings: [review-findings-1.md](T0179-omit-missing-executable-version-and-skills-dir-values/review-findings-1.md).

- [2026-12-05] **[Implement]**
  Addressed round 1: version is omitted when --version exits nonzero, with a failing subtest first.

- [2026-12-05] **[Verify]**
  Reran python scripts/devops.py check after the rework; all stages pass.
  - 1335 fast and 204 slow tests passed.

- [2026-12-05] **[Review]**
  Round 2 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 2 approved by @codex: The nonzero exit regression is fixed and covered by a test with nonempty error output.
  - Findings: [review-findings-2.md](T0179-omit-missing-executable-version-and-skills-dir-values/review-findings-2.md).

- [2026-12-05] **[Complete]**
  Task completed successfully.

