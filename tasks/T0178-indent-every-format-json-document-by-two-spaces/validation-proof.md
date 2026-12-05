## Walkthrough & Validation

### Summary
- `CliLogger.emit_json` indents by two spaces by default; `indent=None` still writes one compact line.
- `lint-markdown`, `processes kill`, and every `config` action now print indented JSON, like the other tools.
- The installed `lint-markdown` entry point test checks the indent of `check`, `rules`, and `config names`.
- The JSON output spec, logging tutorial, migration guide, and CHANGELOG describe the change.

### Red phase
`python -m pytest tests/test_logging.py tests/tools/test_lint_markdown.py -m "slow or not slow" -q -p no:cacheprovider --color=no` with the new tests and before the change (exit 1); distinct error, failure, and summary lines:

```text
[... 18 lines omitted ...]
E               AssertionError: '{"b": [1, 2], "a": "x"}\n' != '{\n  "b": [\n    1,\n    2\n  ],\n  "a": "x"\n}\n'
[... 45 lines omitted ...]
E       AssertionError: '{"files-checked": 34, "issues": []}\n' != '{\n  "files-checked": 34,\n  "issues": []\n}\n'
[... 10 lines omitted ...]
FAILED tests/tools/test_lint_markdown.py::TestEndToEnd::test_script_entry_point_json_output_and_legacy_config_warning
3 failed, 97 passed, 2 subtests passed in 3.98s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1332 passed, 10 skipped, 190 subtests passed in 13.88s
[... 16 lines omitted ...]
======================= 204 passed, 1 skipped in 46.36s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`.venv/Scripts/lint-markdown check --offline docs/tutorials/cli-harness-and-logging.md docs/specs/json-output.md docs/migration-v4.md CHANGELOG.md` (exit 0):

```text
All 4 markdown files passed linting.
```
