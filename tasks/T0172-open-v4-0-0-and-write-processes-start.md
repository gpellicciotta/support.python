---
id: T0172
owner: "@claude"
needs: []
branch: —
worktree: —
status: active
started_at: "2026-12-05T11:01:21Z"
ended_at: —
review: agent
preview: none
protocol: standard
review_status: pending
review_round: 1
review_requested_at: "2026-12-05T11:05:08Z"
---
# T0172: Open v4.0.0 and write processes start times and other dataclass JSON as kebab-case keys and UTC Z times

## Goals
Open version `4.0.0-pre` and start `docs/migration-v4.md` for the JSON changes the JSON guidelines require.
Make `json_serial`, and so `render_output`, write dataclass keys in kebab-case and datetimes as UTC `Z` seconds.
Make `processes list --format json` write `start-time` in UTC instead of a zoneless local `started` time.
Keep Python attribute names unchanged; convert only at the JSON boundary.

## Task Execution Steps
- [x] **[Implement]** Write failing tests for kebab-case dataclass keys, UTC `Z` datetimes, and `processes list` `start-time`.
- [x] **[Verify]**    Run the new tests and record their expected failures.
- [x] **[Implement]** Convert keys and datetimes in `json_serial`, and add `ProcessInfo.to_wire`.
- [x] **[Verify]**    Run the affected tests and the integration scenario.
- [x] **[Doc]**       Bump to `4.0.0-pre`, add `docs/migration-v4.md`, and update the specs, index, and CHANGELOG.md.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-05] **[Doc]**
  Companion task file scaffolded at task creation.

- [2026-12-05] **[Verify]**
  Red then green on the new key and time tests; full devops check passed.

- [2026-12-05] **[Review]**
  Round 1 requested (mode: agent).

