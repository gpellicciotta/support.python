---
id: T0175
owner: "@claude-code"
needs: []
branch: —
worktree: —
status: completed
started_at: "2026-12-05T11:16:11Z"
ended_at: "2026-12-05T11:20:24Z"
review: agent
preview: none
protocol: standard
review_status: approved
review_round: 1
review_requested_at: "2026-12-05T11:19:34Z"
reviewed_by: "@codex"
review_session: codex-20261205-b91be6
completion-commit: 6e55fa261603baf0615b77d6a9322251652361f1
---
# T0175: Rename the agent-files JSON output and skills manifest keys to kebab-case, still reading old manifests

## Goals
Rename the `agent-files list --format json` keys `instructions_file` and `skills_dir` to `instructions-file` and `skills-dir`.
Write `schema-version` in skills manifests, and keep reading manifests that use `schema_version`.
Document kebab-case tool definition keys, which the loader already accepts, and name keys that way in errors.
Change the JSON output spec's common rule to kebab-case field names.

## Task Execution Steps
- [x] **[Implement]** Write failing tests for the `list` keys, the manifest key, and the kebab-case error messages.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Rename the keys, read both manifest spellings, and name kebab-case keys in errors.
- [x] **[Verify]**    Run the affected tests and the installed integration scenario.
- [x] **[Doc]**       Update the JSON output spec, the config spec, the migration guide, and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Implement]**
  Added tests for list keys, manifest spellings, and kebab-case errors; 13 failed as expected with the sources stashed.

- [2026-12-05] **[Implement]**
  Renamed the list keys, wrote schema-version, read both manifest spellings, and named kebab-case keys in errors.

- [2026-12-05] **[Doc]**
  Updated the JSON output spec, config spec, migration guide, and CHANGELOG; kept the review-args placeholders unchanged.

- [2026-12-05] **[Verify]**
  Recorded task outcomes after the full check passed.
  - Files touched: 7.
  - Lines touched: 162.
  - Reopenings: 0.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-05] **[Review]**
  Round 1 approved by @codex: [Decided]** Approved.
  - Findings: [review-findings-1.md](T0175-rename-the-agent-files-json-output-and-skills/review-findings-1.md).

- [2026-12-05] **[Complete]**
  Task completed successfully.

