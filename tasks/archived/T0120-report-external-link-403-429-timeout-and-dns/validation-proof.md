## Walkthrough & Validation
- Errors stay in `issues`; warnings get a `warning:` marker in text and an optional `warnings` array in JSON.
- The classification lives in the new module `src/support_python/markdown/links.py`.
- Certificate failures, redirect loops, and statuses such as 999 stay errors by default.

### Red Run Against the Original Sources
The new tests ran against a `git archive HEAD` export holding the unchanged sources.

Command: `PYTHONPATH={{export}}/src .venv/bin/python -m pytest tests/test_markdown_links.py -q -p no:cacheprovider --tb=no`, exit 1

```text
F.FFF.F..FFFFFFFFFF.FFFFFFFFFFFFFFFF                                     [100%]
=========================== short test summary info ============================
FAILED tests/test_markdown_links.py::test_default_severity_per_status[500-WARNING]
FAILED tests/test_markdown_links.py::test_default_severity_per_status[401-WARNING]
FAILED tests/test_markdown_links.py::test_default_severity_per_status[403-WARNING]
[... 25 lines omitted ...]
FAILED tests/test_markdown_links.py::test_cli_fails_on_named_statuses - Asser...
FAILED tests/test_markdown_links.py::test_cli_reports_warnings_without_failing
FAILED tests/test_markdown_links.py::test_cli_rejects_invalid_status_list - a...
31 failed, 5 passed in 1.27s
```

### All Checks After the Final Change
Command: `.venv/bin/python scripts/devops.py check`, exit 0

```text
All checks passed!
[... lines omitted ...]
1377 passed, 9 skipped, 194 subtests passed in 7.49s
[... lines omitted ...]
======================= 201 passed, 4 skipped in 18.80s ========================
```

### Real CLI Run
A throwaway script served `/403` and `/503` on `127.0.0.1:8765` and ran the installed `lint-markdown` on a sample.

Commands and exit codes are shown in the output.

```text
$ lint-markdown check --rules MD018 sample.md
sample.md:3:7: warning: MD018 [valid-external-links] External link 'http://127.0.0.1:8765/403' failed validation: HTTP 403
sample.md:4:7: warning: MD018 [valid-external-links] External link 'http://127.0.0.1:8765/503' failed validation: HTTP 503
sample.md:5:7: warning: MD018 [valid-external-links] External link 'http://no-such-host-t0120.org/' failed validation: <urlopen error [Errno -2] Name or service not known>
**[WARN]**  All 1 markdown files passed linting with 3 warnings.
exit 0
$ lint-markdown check --rules MD018 --link-error-statuses 403,network sample.md
sample.md:3:7: MD018 [valid-external-links] External link 'http://127.0.0.1:8765/403' failed validation: HTTP 403
sample.md:4:7: warning: MD018 [valid-external-links] External link 'http://127.0.0.1:8765/503' failed validation: HTTP 503
sample.md:5:7: MD018 [valid-external-links] External link 'http://no-such-host-t0120.org/' failed validation: <urlopen error [Errno -2] Name or service not known>
**[WARN]**  Found 2 lint issues and 1 warning across 1 files.
**[ERROR]** Finished lint-markdown check in 0.4s with status: failed
exit 1
```

### Unrelated Finding
`lint-markdown check --offline` from the root reports 7 `MD014` issues under `tests/fixtures/agent_digest/`.
That frozen snapshot is untouched by this task.
