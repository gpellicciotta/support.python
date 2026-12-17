---
id: T0120
owner: "@claude"
session: claude-20261214-a21479
needs: []
branch: task/T0120-report-external-link-403-429-timeout-and-dns
worktree: .plan/work/T0120-report-external-link-403-429-timeout-and-dns
status: completed
started_at: "2026-12-14T06:55:15Z"
ended_at: "2026-12-14T07:02:05Z"
review: agent
preview: none
protocol: standard
usage:
  worker: {turns: 1, duration_s: 339.2, input: 38, output: 30686, cache_read: 1626448, cache_write: 128753}
  review: {turns: 1, duration_s: 51.6, input: 63161, output: 4744, cache_read: 326539}
review_status: approved
review_round: 1
review_requested_at: "2026-12-14T07:01:11Z"
reviewed_by: "@gemini"
review_session: antigravity-20261214-9e4b04
work_duration: 410.8
completion-commit: 2309c00828fcf0d6f9f3710ffd44e247720622ab
---
# T0120: Report external link 403, 429, timeout and DNS failures as warnings, with an option naming HTTP statuses that stay errors

## Goals
Make `lint-markdown check` rule MD018 fail only on external link failures that mean a link is really broken.
Follow [technical-spec.md](T0120-report-external-link-403-429-timeout-and-dns/technical-spec.md).

## Task Execution Steps
- [x] **[Implement]** Implement required changes for T0120.
- [x] **[Verify]**    Verify implementation with automated test suites.
- [x] **[Doc]**       Update documentation and CHANGELOG.md.
- [x] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-14] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-14] **[Implement]**
  Added LinkErrorPolicy, warnings, the --link-error-statuses option and setting, and one 429 retry.

- [2026-12-14] **[Verify]**
  Red run had 31 failures; devops check then passed with fast and slow suites.

- [2026-12-14] **[Doc]**
  Size note: 9 counted files, about 250 lines; option, setting, tests, and docs cannot merge separately.

- [2026-12-14] **[Review]**
  Round 1 requested (mode: agent).

- [2026-12-14] **[Review]**
  Round 1 approved by @gemini: Approved.
  - Findings: [review-findings-1.md](T0120-report-external-link-403-429-timeout-and-dns/review-findings-1.md).

- [2026-12-14] **[Complete]**
  Task completed successfully.

