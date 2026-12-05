## Technical Specifications

### Behavior
- `record_scenario` writes `version` 2 and `start-time` instead of `started_at`, at the top level and in each step.
- Start times are UTC strings such as `2026-01-15T10:00:00Z`, with second precision.
- Step keys become `exit-code`, `request-body`, `video-offset`, and `playback-offset`.
- Gap keys become `playback-offset` and `playback-duration`.
- Other keys, such as `offset`, `duration`, `headers`, and `passed`, keep their names.
- Scenario `expect` takes `exit-code`; `exit_code` raises `ScenarioError` naming `exit-code`.
- `render_recording` converts version 1 keys to version 2 before embedding, and rewrites v1 start times as UTC `Z` seconds.
- The player JavaScript reads only version 2 keys.
- T0119 also changes `recording.py`; keep this change to key names and times.

### Declared Files
- src/support_python/recording.py
- src/support_python/player.py
- tests/test_recording.py
- tests/test_player.py
- docs/specs/scenario-recording.md
- docs/tutorials/scenario-recording.md
- docs/migration-v4.md
- CHANGELOG.md

### Tests
- Unit: a recorded CLI scenario writes version 2 with kebab-case keys and `Z` start times, and no snake_case keys.
- Unit: `exit_code` in a scenario raises an error naming `exit-code`; `exit-code` is accepted.
- Unit: rendering a version 1 recording embeds version 2 keys and a `Z` start time.
- Integration: run `record-session record` and `render` through the entry point, then check both documents.

Completion check: `python scripts/devops.py check` passes, and the player renders both versions.

Size estimate: 11 files, 260 lines
