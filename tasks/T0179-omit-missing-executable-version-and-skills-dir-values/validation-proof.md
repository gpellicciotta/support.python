## Walkthrough & Validation

### Summary
- `agent-files list --format json` omits `executable` and `version` for an unavailable tool.
- It omits `version` when `--version` prints nothing, exits nonzero, fails, or times out, and `skills-dir` when the tool has none.
- The text table keeps the `not found`, `unknown`, and `n/a` placeholders; its guard test passed before the change too.
- The installed entry point test covers a missing tool without a skills directory.
- The JSON output spec, migration guide, and CHANGELOG describe the change.

### Red phase
`python -m pytest tests/tools/test_agent_files.py -k "list_json or list_text or installed_agent_files_sync_and_check" -m "slow or not slow" -q -p no:cacheprovider --color=no` with the new tests and before the change (exit 1); distinct error, failure, and summary lines:

```text
[... 41 lines omitted ...]
E                   AssertionError: Lists differ: [{'to[141 chars]e', 'version': 'unknown', 'instructions-file':[88 chars]/a'}] != [{'to[141 chars]e', 'instructions-file': 'C:\\Users\\giova\\Ap[45 chars]md'}]
[... 42 lines omitted ...]
E           AssertionError: Lists differ: [{'to[73 chars]se, 'executable': 'not found', 'version': 'not[117 chars]/a'}] != [{'to[73 chars]se, 'instructions-file': 'C:\\Users\\giova\\Ap[45 chars]md'}]
[... 45 lines omitted ...]
E           AssertionError: {'too[72 chars]se, 'executable': 'not found', 'version': 'not[177 chars]lls'} != {'too[72 chars]se, 'instructions-file': 'C:\\Users\\giova\\Ap[126 chars]lls'}
[... 200 lines omitted ...]
E           AssertionError: {'too[74 chars]se, 'executable': 'not found', 'version': 'not[119 chars]n/a'} != {'too[74 chars]se, 'instructions-file': 'C:\\Users\\giova\\Ap[47 chars].md'}
[... 16 lines omitted ...]
FAILED tests/tools/test_agent_files.py::SupportPythonAgentFilesCliTests::test_list_json_omits_skills_dir_when_tool_has_none
FAILED tests/tools/test_agent_files.py::SupportPythonAgentFilesCliTests::test_list_json_output_parses_and_contains_documented_keys
[... 2 lines omitted ...]
FAILED tests/tools/test_agent_files.py::ToolRegistryAndAddedToolTests::test_installed_agent_files_sync_and_check_integration
6 failed, 2 passed in 5.30s
```

### Round 1 rework red phase
`python -m pytest tests/tools/test_agent_files.py -k "list_json_omits_version" -q -p no:cacheprovider --color=no` with the nonzero exit subtest and before the return code check (exit 1); distinct error, failure, and summary lines:

```text
[... 44 lines omitted ...]
E                   AssertionError: Lists differ: [{'to[141 chars]e', 'version': 'error: unknown option', 'instr[81 chars]md'}] != [{'to[141 chars]e', 'instructions-file': 'C:\\Users\\giova\\Ap[45 chars]md'}]
[... 20 lines omitted ...]
1 failed, 1 passed, 3 subtests passed in 2.63s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1335 passed, 10 skipped, 194 subtests passed in 13.37s
[... 16 lines omitted ...]
======================= 204 passed, 1 skipped in 46.14s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`.venv/Scripts/lint-markdown check --offline docs/specs/json-output.md docs/migration-v4.md CHANGELOG.md` (exit 0):

```text
All 3 markdown files passed linting.
```
