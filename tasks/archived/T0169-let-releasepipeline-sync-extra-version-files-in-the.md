---
id: T0169
owner: "@codex"
session: codex-20261203-5c4c29
needs: []
branch: task/T0169-let-releasepipeline-sync-extra-version-files-in-the
worktree: .plan/work/T0169-let-releasepipeline-sync-extra-version-files-in-the
status: completed
started_at: "2026-12-03T17:12:08Z"
ended_at: "2026-12-03T17:21:25Z"
review: agent
preview: none
protocol: standard
usage:
  worker: {turns: 3, duration_s: 365.6, input: 113283, output: 6955, cache_read: 2743936, cache_write: 0}
  review: {turns: 1, duration_s: 108.9, input: 24863, output: 1392, cache_read: 422144, cache_write: 0}
work_duration: 539.9
review_status: approved
review_round: 1
review_requested_at: "2026-12-03T17:19:11Z"
reviewed_by: "@codex"
review_session: codex-20261203-fcd500
completion-commit: 35fdb0ec3dffe9d9903fbf3544f041f0860ffc33
---
# T0169: Let ReleasePipeline sync extra version files in the freeze commit, so npm workspace monorepos release in lockstep

## Goals
`ReleasePipeline` freezes only the one manifest that `write_version` resolves, staging just it and `CHANGELOG.md`.
`sync_versions` runs only after tagging and publishing, when the next development version opens.
In support.js, root and `packages/words` share one version, so a release would tag and publish `support-words.js` at `-pre`.
support.js therefore refuses `devops release` in its `SupportJsProject.release()` override (support.js commit `f69f055`).
Run the version-sync hook in the freeze step too, with the release version, staging its paths in the release commit.
Keep existing adapters working and list the new step in dry runs.
Then support.js can drop its refusal; record that there as a follow-up.

## Task Execution Steps
- [x] **[Decide]**    Choose between reusing `sync_versions` at freeze and adding a separate freeze hook.
- [x] **[Implement]** Add failing pipeline tests for freeze-time sync, staging, dry-run listing, and hook failure.
- [x] **[Verify]**    Run the new tests and capture their failure output.
- [x] **[Implement]** Call the hook in the freeze step and stage its paths in the release commit.
- [x] **[Verify]**    Run the fast and slow suites and confirm the new tests pass.
- [x] **[Doc]**       Update documentation and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-11-23] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-03] **[Decide]**
  Reuse sync_versions for freeze and development; existing overrides now run at freeze.

- [2026-12-03] **[Doc]**
  Follow-up for support.js: remove the release refusal after adopting freeze-time version synchronization.

- [2026-12-03] **[Verify]**
  Fast suite passed 1293 tests; pipeline slow suite passed 36 tests. Changed Markdown passed lint; frozen fixtures fail repository-wide lint.

- [2026-12-03] **[Verify]**
  Completion validation found 2 errors; pending fix turn 1 of 2.
  - TF019.
  - TF020.

- [2026-12-03] **[Decided]**
  Reuse sync_versions for freeze and development; existing overrides also receive the release version.

- [2026-12-03] **[Implement]**
  Added freeze synchronization and regression coverage for staging, dry runs, failures, and workspace manifests.

- [2026-12-03] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-03] **[Review]**
  Round 1 approved by @codex: [Decided]** Approved.
  - Findings: [review-findings-1.md](T0169-let-releasepipeline-sync-extra-version-files-in-the/review-findings-1.md).

- [2026-12-03] **[Complete]**
  Task completed successfully.

