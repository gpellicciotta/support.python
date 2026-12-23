## Walkthrough & Validation

### Summary
- `record-session` redacts an output, request body, or header value holding a JSON object or array structurally.
- Secret-key strings, objects, and arrays become `"[redacted]"`; numbers, booleans, and nulls stay; other strings get the text rules.
- The redacted document keeps its layout, CRLF, LF, or CR line endings, surrounding whitespace, and non-ASCII text, and stays valid JSON.
- Other text keeps the text rules.
- The installed `record-session record` test now serves a body with secrets and checks the recorded JSON.
- The scenario recording spec and CHANGELOG describe the change.

### Red phase
`python -m pytest tests/test_recording.py -m "slow or not slow" -q -p no:cacheprovider --color=no` with the new tests and the source change stashed (exit 1); distinct error, failure, and summary lines:

```text
[... 14 lines omitted ...]
E       AttributeError: module 'support_python.recording' has no attribute '_redact_body'. Did you mean: '_redact_text'?
[... 83 lines omitted ...]
E           json.decoder.JSONDecodeError: Expecting value: line 1 column 54 (char 53)
[... 86 lines omitted ...]
E           json.decoder.JSONDecodeError: Expecting value: line 1 column 69 (char 68)
[... 3 lines omitted ...]
FAILED tests/test_recording.py::test_json_body_redaction_keeps_secrets_quoted_and_body_valid[2]
FAILED tests/test_recording.py::test_text_that_is_not_a_json_object_or_array_keeps_the_text_rules
FAILED tests/test_recording.py::test_json_body_redaction_keeps_secrets_quoted_and_body_valid[None]
FAILED tests/test_recording.py::test_rest_step_redacts_json_bodies_and_header_values_structurally
FAILED tests/test_recording.py::test_json_body_redaction_keeps_layout_line_endings_and_text
FAILED tests/test_recording.py::test_record_session_records_and_renders_a_version_2_rest_scenario
6 failed, 10 passed, 6 skipped in 3.26s
```

### Round 1 rework red phase
`python -m pytest tests/test_recording.py -k layout -q -p no:cacheprovider --color=no` with the CR-only assertion and before the line ending fix (exit 1); distinct error, failure, and summary lines:

```text
[... 15 lines omitted ...]
E       assert '{"token": "[redacted]"}\r' == '{\r  "token"...dacted]"\r}\r'
[... 10 lines omitted ...]
FAILED tests/test_recording.py::test_json_body_redaction_keeps_layout_line_endings_and_text
1 failed in 2.15s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1340 passed, 10 skipped, 194 subtests passed in 13.28s
[... 16 lines omitted ...]
======================= 204 passed, 1 skipped in 46.04s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`.venv/Scripts/lint-markdown check --offline docs/specs/scenario-recording.md CHANGELOG.md` (exit 0):

```text
All 2 markdown files passed linting.
```
