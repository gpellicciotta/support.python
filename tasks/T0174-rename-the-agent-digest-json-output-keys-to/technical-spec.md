## Technical Specifications

### Behavior
- `generate --format json` prints `ok`, `dry-run`, `digest`, `skills`, and `issues`.
- The `digest` object of `generate` and `check` has `path`, `status`, `bytes`, and `max-bytes`.
- Status values and issue `check` values are already kebab-case and stay unchanged.
- Digest front-matter keys are a separate input format and stay unchanged.

### Declared Files
- src/support_python/tools/agent_digest.py
- tests/tools/test_agent_digest.py
- docs/specs/json-output.md
- docs/tools/agent-digest.md
- docs/migration-v4.md
- CHANGELOG.md

### Tests
- Unit: the `generate` and `check` JSON documents carry `dry-run` and `max-bytes`, and no snake_case keys.
- Integration: run `agent-digest generate --dry-run --format json` and `check --format json` through the entry point on a temporary tree and check the keys.

Completion check: `python scripts/devops.py check` passes, and the integration test reads only kebab-case keys.

Size estimate: 6 files, 80 lines
