## Technical Specifications

### Behavior
- `check --format json` prints `files-checked` and `issues`.
- `fix --format json` prints `dry-run`, `files-checked`, `fixed`, and `issues`.
- Each issue has `path`, `line`, `column`, `rule-id`, `rule-name`, `message`, and `fixable`.
- `rules` prints each `scope` with dashes, such as `document-pre`, `raw-line`, and `code-fence`, in text and JSON.
- `Rule.scope` values and the `_SCOPE_RULE_ORDER` keys stay unchanged, so existing plugins keep working.

### Declared Files
- src/support_python/markdown/lint.py
- src/support_python/tools/lint_markdown.py
- tests/tools/test_lint_markdown.py
- docs/specs/json-output.md
- docs/tools/lint-markdown.md
- docs/migration-v4.md
- tests/test_markdown_plugins.py

### Tests
- Unit: `LintIssue.to_dict` returns `rule-id` and `rule-name`.
- Integration: run `lint-markdown check`, `fix --dry-run`, and `rules` with `--format json` on a temporary file and check the keys and scope values.

Completion check: `python scripts/devops.py check` passes, and the integration test reads only kebab-case keys.

Size estimate: 6 files, 90 lines
