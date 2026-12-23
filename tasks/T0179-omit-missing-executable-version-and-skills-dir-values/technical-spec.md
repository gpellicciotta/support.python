## Technical Specifications

### Behavior
- `collect_tools_info` leaves out `executable` and `version` when the command cannot be resolved; `available` is `false`.
- It leaves out `version` when `--version` prints nothing, exits nonzero, fails to start, or times out.
- It leaves out `skills-dir` when the tool definition has no skills directory.
- `tool`, `command`, `available`, and `instructions-file` are always present.
- The `list` text table still shows `not found`, `unknown`, and `n/a` in those cells.

### Declared Files
- src/support_python/tools/agent_files.py
- tests/tools/test_agent_files.py
- docs/specs/json-output.md
- docs/migration-v4.md
- CHANGELOG.md

### Tests
- Unit: an unresolved command gives an entry without `executable` and `version`.
- Unit: a tool without a skills directory gives an entry without `skills-dir`.
- Unit: an available tool whose `--version` prints nothing gives an entry without `version`.
- Unit: the text table shows `not found`, `unknown`, and `n/a` for those cases.
- Integration: the installed `agent-files list --format json` omits `executable`, `version`, and `skills-dir` for a missing tool without skills.

Completion check: `python scripts/devops.py check` passes, and no `list` JSON entry holds a placeholder string.

Size estimate: 5 files, 90 lines
