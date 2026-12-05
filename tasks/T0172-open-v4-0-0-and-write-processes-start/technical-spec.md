## Technical Specifications

### Behavior
- `json_serial` returns a dataclass as a dictionary of its fields, with each field name's underscores replaced by dashes.
- Nested values, including nested dataclasses and lists, keep being serialized by `json.dumps` and `json_serial`.
- `json_serial` writes a `datetime` as `YYYY-MM-DDTHH:MM:SSZ` in UTC; a naive datetime counts as local time.
- `json_serial` writes a `date` as `YYYY-MM-DD`.
- Objects with `to_wire` keep taking precedence.
- `ProcessInfo.to_wire` returns `pid`, `ppid`, `name`, `start-time`, and `cwd`; `start-time` and `cwd` may be `null`.
- The `processes list` text table is unchanged.

### Declared Files
- src/support_python/tables.py
- src/support_python/processes.py
- tests/test_tables.py
- tests/tools/test_processes.py
- docs/specs/json-output.md
- docs/index.md
- README.md
- AGENTS.md
- pyproject.toml

### Tests
- Unit: `json_serial` turns `snake_case` dataclass fields into kebab-case keys, including in nested dataclasses.
- Unit: aware, naive, and date values serialize as UTC `Z` seconds and `YYYY-MM-DD`.
- Unit: `ProcessInfo.to_wire` writes `start-time` in UTC and `null` for unknown values.
- Integration: run `processes list --descendants-of {{pid}} --format json` on a real child process and check its keys and `Z` time.

Completion check: `python scripts/devops.py check` passes, and the integration test reads a `Z` `start-time`.

Size estimate: 9 files, 160 lines
Size note: the migration guide and version bump belong with the first breaking change; the remaining files are small reference updates.
