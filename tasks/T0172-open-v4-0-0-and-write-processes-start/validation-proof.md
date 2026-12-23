## Walkthrough & Validation

### Summary
- `json_serial` writes dataclass fields as kebab-case keys, datetimes as UTC `Z` seconds, and dates as `YYYY-MM-DD`.
- `ProcessInfo.to_wire` gives `processes list --format json` its `start-time` key in UTC.
- Version is `4.0.0-pre`; `docs/migration-v4.md` is new and linked from the index, README, and AGENTS.md.

### Red phase
`python -m pytest tests/test_tables.py tests/tools/test_processes.py -m "slow or not slow" -q` before the change (exit 1), assertion lines only:

```text
E       AssertionError: assert '2026-09-18T1....987654+02:00' == '2026-09-18T12:00:00Z'
E         
E         - 2026-09-18T12:00:00Z
E         + 2026-09-18T14:00:00.987654+02:00
E       AssertionError: '2026-09-18T12:00:00+00:00' != '2026-09-18T12:00:00Z'
E       - 2026-09-18T12:00:00+00:00
E       ?                    ^^^^^^
E       + 2026-09-18T12:00:00Z
E       ?                    ^
E       AssertionError: assert [{'session_id...xample.com'}}] == [{'session-id...xample.com'}}]
E         
E         
E           assert [30416, 34048] == [34048]
E             
E             Left contains one more item: 34048
E             Use -v to get more diff
E       AttributeError: 'ProcessInfo' object has no attribute 'to_wire'
FAILED tests/test_tables.py::test_json_serial_writes_times_in_utc_with_second_precision
FAILED tests/test_tables.py::TablesTests::test_json_serial_supported_types - ...
FAILED tests/test_tables.py::test_json_serial_writes_dataclass_fields_as_kebab_case_keys
FAILED tests/tools/test_processes.py::test_processes_list_json_reports_kebab_case_keys_and_utc_start_time
FAILED tests/tools/test_processes.py::test_process_info_to_wire_writes_start_time_in_utc
5 failed, 25 passed in 5.47s
```

The first integration run failed on a Windows launcher child, so its assertion now accepts descendants.
With `tables.py` and `processes.py` stashed, `python -m pytest tests/tools/test_processes.py -k utc_start_time -m "slow or not slow" -q` fails on the keys (exit 1):

```text
E               AssertionError: assert {'cwd', 'name...d', 'started'} == {'cwd', 'name... 'start-time'}
E                 Extra items in the left set:
E                 'started'
E                 Extra items in the right set:
E                 'start-time'
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1322 passed, 10 skipped, 181 subtests passed in 13.83s
[... 16 lines omitted ...]
======================= 199 passed, 3 skipped in 45.38s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`lint-markdown check --offline docs README.md AGENTS.md CHANGELOG.md` (exit 0):

```text
All 37 markdown files passed linting.
```
