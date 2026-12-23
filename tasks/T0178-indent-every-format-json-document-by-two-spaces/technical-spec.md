## Technical Specifications

### Behavior
- `CliLogger.emit_json(payload)` writes `json.dumps(payload, indent=2)` and a newline.
- `emit_json(payload, indent=None)` keeps writing one compact line.
- `lint-markdown` `check`, `fix`, and `rules`, `processes kill`, and every `config` action then print indented documents.
- The JSON output spec's common rules state the two-space indent; parsers must still not depend on whitespace.

### Declared Files
- src/support_python/logging.py
- tests/test_logging.py
- tests/tools/test_lint_markdown.py
- docs/specs/json-output.md
- docs/tutorials/cli-harness-and-logging.md
- docs/migration-v4.md
- CHANGELOG.md

### Tests
- Unit: `emit_json` indents by two spaces by default and writes one line with `indent=None`.
- Integration: the installed `lint-markdown check --format json` and `rules --format json` print two-space-indented documents.

Completion check: `python scripts/devops.py check` passes, and every tool prints indented JSON.

Size estimate: 7 files, 60 lines
