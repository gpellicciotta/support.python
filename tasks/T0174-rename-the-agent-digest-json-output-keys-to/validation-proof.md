## Walkthrough & Validation

### Summary
- `generate --format json` writes `dry-run`; the `digest` object of `generate` and `check` writes `max-bytes`.
- Tests assert that the `generate` and `check` documents hold no snake_case keys, through `main` and the installed script.
- The tool reference examples now show one key per line; the JSON spec, migration guide, and CHANGELOG list the renames.

### Red phase
With the new tests in place and before the rename, `python -m pytest tests/tools/test_agent_digest.py -m "slow or not slow" -q -p no:cacheprovider` (exit 1); distinct error, failure, and summary lines:

```text
[... 44 lines omitted ...]
E           AssertionError: {'ok'[93 chars] 'max_bytes': 20480}, 'skills': [{'name': 'sam[109 chars]: []} != {'ok'[93 chars] 'max-bytes': 20480}, 'skills': [{'name': 'sam[109 chars]: []}
[... 43 lines omitted ...]
E       AssertionError: 'max-bytes' not found in {'path': 'guidelines/agent-digest.md', 'status': 'up-to-date', 'bytes': 6281, 'max_bytes': 20480}
[... 16 lines omitted ...]
E           KeyError: 'dry-run'
[... 33 lines omitted ...]
E       KeyError: 'dry-run'
[... 3 lines omitted ...]
FAILED tests/tools/test_agent_digest.py::TestCheckJsonFormat::test_fresh_output_reports_ok_document
FAILED tests/tools/test_agent_digest.py::TestGenerateAgentDigestEndToEnd::test_installed_check_json_keeps_stdout_pure
FAILED tests/tools/test_agent_digest.py::GenerateJsonFormatTests::test_json_dry_run_reports_statuses_and_writes_nothing
FAILED tests/tools/test_agent_digest.py::GenerateJsonFormatTests::test_json_reports_created_then_unchanged_then_updated
FAILED tests/tools/test_agent_digest.py::TestGenerateAgentDigestEndToEnd::test_installed_generate_dry_run_json_uses_kebab_case_keys
5 failed, 54 passed, 23 subtests passed in 4.91s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1323 passed, 10 skipped, 181 subtests passed in 14.08s
[... 16 lines omitted ...]
======================= 200 passed, 3 skipped in 46.25s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`.venv/Scripts/lint-markdown check --offline docs/specs/json-output.md docs/tools/agent-digest.md docs/migration-v4.md CHANGELOG.md` (exit 0):

```text
All 4 markdown files passed linting.
```
