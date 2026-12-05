## Walkthrough & Validation

### Summary
- `record_scenario` writes version 2: kebab-case keys and UTC `Z` start times at second precision.
- Scenarios take `expect.exit-code`; `exit_code` fails with `use 'exit-code' instead of 'exit_code'`.
- `render_recording` upgrades version 1 keys and start times before embedding; the player script reads only version 2 keys.
- The spec documents every recording, step, and gap field, including `command`, `method`, `url`, and `request-body`.
- Playwright 1.64.1 was installed into the dev venv, so the browser tests now run here; both versions play.
- `test_offline_player_controls_themes_and_accessibility` already failed at HEAD on a stale `.web-marker` assertion.
  Commit 8854eb5 removed those markers; this task dropped the assertion.
- Six CLI recording tests need a POSIX pseudo-terminal and skip on Windows; CI on Ubuntu runs them.
  Their key renames (`exit-code`, `playback-duration`, `video-offset`) are unverified locally.

### Red phase
With the new tests in place and before the change, `python -m pytest tests/test_recording.py tests/test_player.py tests/test_recording_api.py -m "slow or not slow" -q -p no:cacheprovider` (exit 1); distinct error, failure, and summary lines:

```text
[... 29 lines omitted ...]
E       KeyError: 'request-body'
[... 8 lines omitted ...]
E           AssertionError: started_at
E           assert 'started_at' not in '<!DOCTYPE h...>\n</html>\n'
[... 86 lines omitted ...]
E           support_python.recording.ScenarioError: invalid expectations for cli
[... 42 lines omitted ...]
E               support_python.recording.ScenarioError: step 1: invalid expectations for cli
[... 22 lines omitted ...]
E       assert 1 == 2
[... 8 lines omitted ...]
E       AssertionError: assert {'version': 1...d': True, ...} == {'version': 2...d': True, ...}
[... 51 lines omitted ...]
E       assert (1 == 2)
[... 46 lines omitted ...]
E           AssertionError: assert False
[... 51 lines omitted ...]
E           AssertionError: assert 'CLI' == 'exit 0'
[... 6 lines omitted ...]
FAILED tests/test_recording.py::test_rest_step_records_its_method_and_url - K...
FAILED tests/test_player.py::test_player_script_reads_only_version_2_keys - A...
FAILED tests/test_recording.py::test_scenario_expectations_take_exit_code_in_kebab_case
FAILED tests/test_recording.py::test_recording_writes_version_2_with_kebab_case_keys_and_utc_start_times
FAILED tests/test_player.py::test_render_recording_upgrades_version_1_keys_and_start_times
FAILED tests/test_recording.py::test_record_session_records_and_renders_a_version_2_rest_scenario
FAILED tests/test_player.py::test_offline_player_controls_themes_and_accessibility[1]
FAILED tests/test_player.py::test_offline_player_controls_themes_and_accessibility[2]
8 failed, 24 passed, 6 skipped in 6.39s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1331 passed, 10 skipped, 190 subtests passed in 13.70s
[... 16 lines omitted ...]
======================= 204 passed, 1 skipped in 47.22s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`.venv/Scripts/lint-markdown check --offline docs/specs/scenario-recording.md docs/migration-v4.md CHANGELOG.md docs/tutorials/scenario-recording.md` (exit 0):

```text
All 4 markdown files passed linting.
```
