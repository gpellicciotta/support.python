---
id: T0117
owner: "@codex"
needs: []
branch: task/T0117-add-a-scenario-recorder-that-runs-cli-commands
worktree: .plan/work/T0117-add-a-scenario-recorder-that-runs-cli-commands
status: active
started_at: "2026-12-03T09:07:32Z"
ended_at: —
review: agent
preview: none
protocol: standard
---
# T0117: Add a scenario recorder that runs CLI commands, REST calls and Playwright web steps for real and records them

## Goals
Add `support_python.recording` and a `record-session` tool. A scenario is a Markdown file of steps: a title, a one-line narration, then one command, one REST request, or one Playwright web action, and optional expectations (exit code, JSON field values). The recorder runs each step for real in a pseudo-terminal, an HTTP client or Playwright, keeps real timing, compresses waits above a threshold into a marked gap instead of faking speed, applies redaction rules (tokens, cookies, passwords, absolute paths, host names), fails on unmet expectations, and writes one JSON recording with steps, timestamps, outputs and, for web steps, a video with step offsets. Specify the scenario and recording formats in a spec first; tests first; cover each step kind with a unit test and an end-to-end test recording a tiny scenario.

## Task Execution Steps
- [ ] **[Implement]** Implement required changes for T0117.
- [ ] **[Verify]**    Verify implementation with automated test suites.
- [ ] **[Doc]**       Update documentation and CHANGELOG.md.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.
