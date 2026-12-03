---
id: T0112
owner: "@claude"
session: claude-20261116-53f6c0
needs: []
branch: task/T0112-make-the-harness-version-action-reject-extra-arguments
worktree: .plan/work/T0112-make-the-harness-version-action-reject-extra-arguments
status: completed
started_at: "2026-11-16T09:23:22Z"
ended_at: "2026-11-16T09:31:16Z"
review: agent
preview: none
protocol: standard
usage:
  worker: {turns: 4, duration_s: 807.8, input: 112, output: 19232, cache_read: 2795102, cache_write: 126568}
  review: {turns: 2, duration_s: 48.2, input: 20, output: 3066, cache_read: 334828, cache_write: 46012}
work_duration: 473.3
review_status: approved
review_round: 1
review_requested_at: "2026-11-16T09:30:45Z"
reviewed_by: "@claude"
review_session: claude-20261116-c4b787
completion-commit: 6f34fa5dd0757b2a9bb03800b4f39274b9e6e40f
---
# T0112: Make the harness version action reject extra arguments, suggesting versions when the tool has it

## Goals
`ToolHarness.run` answers `version` with the banner and exit 0, silently ignoring any further positional arguments.
So `devops.py version 3.4.0-pre` looks like it succeeded while it changed nothing; the intended action was `versions 3.4.0-pre`.
Make `version` with a positional argument fail with exit 2, an error naming the argument, and the usage line.
When the tool registers a `versions` action, the error also suggests `{{tool}} versions {{argument}}`.
Leading options that move after `version`, such as `--log-level DEBUG version`, keep working, option values included.

## Task Execution Steps
- [x] **[Read]**      Read ToolHarness.run, _reorder_leading_options, and the version tests in tests/test_cli.py.
- [x] **[Implement]** Author tests for rejected arguments, the versions hint, and kept leading options.
- [x] **[Verify]**    Run tests/test_cli.py and capture the expected failures.
- [x] **[Implement]** Reject positional arguments after version in ToolHarness.run, with the versions hint.
- [x] **[Verify]**    Run tests/test_cli.py and tests/test_devops_cli.py, then the full test suite.
- [x] **[Doc]**       Update the CLI harness tutorial and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-11-14] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-11-16] **[Verify]**
  Completion validation found 2 errors; pending fix turn 1 of 2.
  - TF018.
  - TF020.

- [2026-11-16] **[Read]**
  Read ToolHarness.run, _reorder_leading_options, and the version tests.

- [2026-11-16] **[Implement]**
  Authored tests for rejected arguments, the versions hint, and kept leading options.

- [2026-11-16] **[Verify]**
  New tests failed with exit 0 instead of 2, as expected.

- [2026-11-16] **[Implement]**
  Rejected positional arguments after version, skipping known option values, with the versions hint.

- [2026-11-16] **[Verify]**
  Full check passed: 1293 tests, lint, and build.

- [2026-11-16] **[Doc]**
  Updated the CLI harness tutorial and CHANGELOG.md.
  - Files touched: 3.
  - Lines touched: 91.
  - Reopenings: 0.

- [2026-11-16] **[Review]**
  Round 1 requested (mode: agent).

- [2026-11-16] **[Review]**
  Round 1 approved by @claude: `version` with a positional argument now exits 2 with the argument named, the usage line, and a `versions` hint when.
  - Findings: [review-findings-1.md](T0112-make-the-harness-version-action-reject-extra-arguments/review-findings-1.md).

- [2026-11-16] **[Complete]**
  Task completed successfully.

