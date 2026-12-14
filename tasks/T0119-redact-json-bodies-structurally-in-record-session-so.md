---
id: T0119
owner: "@gemini"
session: antigravity-20261214-de6896
needs: []
branch: task/T0119-redact-json-bodies-structurally-in-record-session-so
worktree: .plan/work/T0119-redact-json-bodies-structurally-in-record-session-so
status: active
started_at: "2026-12-14T07:02:22Z"
ended_at: —
review: agent
preview: none
protocol: standard
---
# T0119: Redact JSON bodies structurally in record-session, so redacted secrets stay quoted strings and bodies stay valid JSON

## Goals
A recorded REST response containing `"csrf-token":"..."` became `"csrf-token":[redacted]`, which is invalid JSON, so the player could not pretty-print it. When a step's output, request body or header value parses as JSON, walk it: replace the values of secret keys with the string `"[redacted]"` (keeping numbers), apply the text redaction rules to other string values only, and serialize it back. Test first with a body holding a token, a number under a secret-looking key and a machine path.

## Task Execution Steps
- [x] **[Implement]** Implement required changes for T0119.
- [ ] **[Verify]**    Verify implementation with automated test suites.
- [ ] **[Doc]**       Update documentation and CHANGELOG.md.
- [ ] **[Review]**    Obtain review approval of the finished work before completion.

## Execution Log
- [2026-12-03] **[Doc]**
  Companion task file scaffolded at task creation.
