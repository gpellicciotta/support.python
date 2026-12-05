## Technical Specifications

### Behavior
- Every JSON example in `docs/specs/json-output.md` uses a `jsonc` block, a two-space indent, and one key per line.
- Short lists of plain values stay on one line, as the documentation guidelines allow.
- Keys present only in some documents carry `// optional`; nullable keys that are always present do not.
- Each documented command has an example: `processes kill`, `agent-files list`, `agent-digest check`, `lint-markdown fix` and `rules`.
- `git-repository-backup list` and `backup`, and the `config` commands, get examples too.
- `docs/specs/scenario-recording.md` already follows these rules since T0176.

### Declared Files
- docs/specs/json-output.md
- CHANGELOG.md

### Tests
- No automated test applies: the change is documentation only.
- Verify with `lint-markdown check --offline` and a script that strips `// optional` comments and parses each example.

Completion check: the spec passes the Markdown linter, and every example parses as JSON once comments are stripped.

Size estimate: 1 file, 180 lines
