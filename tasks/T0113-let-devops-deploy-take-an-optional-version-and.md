---
id: T0113
owner: "@claude"
session: claude-20261116-7f304e
needs: []
branch: task/T0113-let-devops-deploy-take-an-optional-version-and
worktree: .plan/work/T0113-let-devops-deploy-take-an-optional-version-and
status: completed
started_at: "2026-11-16T09:31:34Z"
ended_at: "2026-11-16T09:41:59Z"
review: agent
preview: none
protocol: standard
usage:
  worker: {turns: 4, duration_s: 1102.0, input: 156, output: 56348, cache_read: 5519784, cache_write: 156770}
  review: {turns: 2, duration_s: 65.4, input: 28, output: 4560, cache_read: 557120, cache_write: 70644}
work_duration: 625.4
review_status: approved
review_round: 1
review_requested_at: "2026-11-16T09:41:20Z"
reviewed_by: "@claude"
review_session: claude-20261116-4b0a1b
completion-commit: d543ad49cff00566fa405de97063b06e8f093453
---
# T0113: Let devops deploy take an optional version and deploy it from a temporary worktree of its tag

## Goals
Let `deploy` take an optional version and deploy that release from a temporary worktree of its tag.
The active working tree, index, and branch stay untouched, so deploying works from `main` after a release.
Bare `deploy` keeps its current behavior.
See the companion technical specification for behavior and tests.

## Task Execution Steps
- [x] **[Implement]** Author failing unit and integration tests from the technical specification.
- [x] **[Verify]**    Run the new tests and confirm they fail for the right reason.
- [x] **[Implement]** Add `root` to `DeployContext` and run command steps there.
- [x] **[Implement]** Add the version argument, temporary worktree, tag checks, and guaranteed cleanup.
- [x] **[Verify]**    Run the deploy tests and the full fast suite.
- [x] **[Doc]**       Update devops-scripts.md and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-11-16] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-11-16] **[Verify]**
  Completion validation found 2 errors; pending fix turn 1 of 2.
  - TF018.
  - TF020.

- [2026-11-16] **[Implement]**
  Added 18 failing versioned-deploy tests to tests/test_devops_deploy.py from the technical specification.

- [2026-11-16] **[Verify]**
  Ran the new tests before implementing; all 18 failed because the CLI rejected the version argument.

- [2026-11-16] **[Implement]**
  Added DeployContext.root, defaulting to the project root, and ran command steps in it.

- [2026-11-16] **[Implement]**
  Added the optional VERSION argument, temporary tag worktree, tag checks, and guaranteed cleanup with warn-only removal failures.

- [2026-11-16] **[Verify]**
  Deploy tests pass with 46 passed, and the full fast suite passes with 1293 passed; ruff is clean.

- [2026-11-16] **[Doc]**
  Updated devops-scripts.md and CHANGELOG.md for deploy VERSION and DeployContext.root.

- [2026-11-16] **[Review]**
  Round 1 requested (mode: agent).

- [2026-11-16] **[Review]**
  Round 1 approved by @claude: Work meets the goals and the technical spec.
  - Findings: [review-findings-1.md](T0113-let-devops-deploy-take-an-optional-version-and/review-findings-1.md).

- [2026-11-16] **[Complete]**
  Task completed successfully.

