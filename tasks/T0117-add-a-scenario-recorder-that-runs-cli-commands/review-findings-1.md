---
task: T0117
round: 1
verdict: rejected
blocking: 2
reviewer: "@codex"
reviewed_at: 2026-12-03T09:16:52Z
reviewed_commit: "d5f48f5"
base_commit: "e53ca40"
branch: task/T0117-add-a-scenario-recorder-that-runs-cli-commands
session: codex-20261203-93ada9
session_agent: codex
session_created_at: 2026-12-03T09:15:49Z
---
# Review Findings: Task T0117 (Round 1)

## Summary
**[Decided]** Rejected round 1. Two redaction defects can expose sensitive content in the recording.
Seven focused tests and the real Chromium end-to-end test passed. Ruff and the Git diff whitespace check passed.

## Defects
1. Blocking. [recording.py](../../work/T0117-add-a-scenario-recorder-that-runs-cli-commands/src/support_python/recording.py) lines 316–329 rewrite text before matching explicit literals. A configured literal of `alpha example.test omega` produces `alpha [redacted] omega`, as confirmed by a direct check. The same check showed that the quoted path `/home/demo/Private Folder/report.txt` leaves `Folder/` visible. These cases defeat documented literal and absolute-path redaction.

2. Blocking. The recorder publishes the native Chromium video directly at lines 467–483 of the same file. Configured redactions therefore leave sensitive text visible in video frames, including a token echoed by a page. The format spec acknowledges this behavior and delegates sanitization to the author. The task requires the recorder to apply redaction when recording web steps.

## Process Gaps
The task companion lacks the technical specification required by TF028. The execution log mentions planned cases, and the validation proof captures the failing and passing runs. Neither provides the required companion test specification with explicit unit and integration cases.

## Required Rework
- Apply configured literal rules before overlapping substitutions can break a match. Cover complete quoted absolute paths with spaces.
- Apply scenario redaction to exported browser footage while preserving real timing and step offsets.
- Add regression tests for overlapping literals, paths with spaces, and rendered sensitive text. Record the cases in the companion specification.
