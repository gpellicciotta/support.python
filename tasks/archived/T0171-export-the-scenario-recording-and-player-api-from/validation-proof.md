## Walkthrough & Validation

### Summary
- `recording.py` and `player.py` declare `__all__` with their seven public names.
- The package root re-exports them under a `# Recording` group.
- `docs/tutorials/scenario-recording.md` covers validating, recording, and rendering; the index and tool page link it.
- New tests live in `tests/test_recording_api.py` instead of the two declared test files, keeping API checks together.

### Red phase
`python -m pytest tests/test_recording_api.py -m "slow or not slow"` before the change (exit 1):

```text
>               title, steps = support_python.load_scenario(source)
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E               AttributeError: module 'support_python' has no attribute 'load_scenario'

tests\test_recording_api.py:64: AttributeError
=========================== short test summary info ===========================
FAILED tests/test_recording_api.py::test_public_names_are_listed_and_re_exported[support_python.recording-names0]
FAILED tests/test_recording_api.py::test_public_names_are_listed_and_re_exported[support_python.player-names1]
FAILED tests/test_recording_api.py::test_private_helpers_stay_out_of_every_all[support_python.recording]
FAILED tests/test_recording_api.py::test_private_helpers_stay_out_of_every_all[support_python.player]
FAILED tests/test_recording_api.py::test_root_api_records_a_rest_scenario_and_renders_its_player
========================= 5 failed, 1 passed in 3.12s =========================
```

The Playwright import test passed in the red phase too; it guards the new root imports against eager Playwright loading.

### Green phase
`python -m pytest tests/test_recording_api.py -m "slow or not slow" -v` after the change (exit 0):

```text
[gw3] [ 16%] PASSED tests/test_recording_api.py::test_private_helpers_stay_out_of_every_all[support_python.player]
[gw0] [ 33%] PASSED tests/test_recording_api.py::test_public_names_are_listed_and_re_exported[support_python.recording-names0]
[gw1] [ 50%] PASSED tests/test_recording_api.py::test_public_names_are_listed_and_re_exported[support_python.player-names1]
[gw2] [ 66%] PASSED tests/test_recording_api.py::test_private_helpers_stay_out_of_every_all[support_python.recording]
[gw4] [ 83%] PASSED tests/test_recording_api.py::test_importing_the_package_does_not_import_playwright
[gw5] [100%] PASSED tests/test_recording_api.py::test_root_api_records_a_rest_scenario_and_renders_its_player
============================== 6 passed in 3.22s ==============================
```

### Full checks
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
182 files already formatted
[... 25 lines omitted ...]
1319 passed, 10 skipped, 181 subtests passed in 17.57s
[... 16 lines omitted ...]
======================= 198 passed, 3 skipped in 51.19s =======================
[... 346 lines omitted ...]
Successfully built support_python-3.4.4rc0.tar.gz and support_python-3.4.4rc0-py3-none-any.whl
```

### Docs and CLI
`python -m support_python.tools.lint_markdown check --offline docs README.md CHANGELOG.md` (exit 0):

```text
All 35 markdown files passed linting.
```

`python -m support_python.tools.record_session record check-service.md --output out.json --dry-run` (exit 0):

```text
Validated 3 steps. No actions ran.
```

### Review round 1 rework
Bumped to `3.5.0-pre` in `pyproject.toml` and `CHANGELOG.md` for the new public API.
Split the tutorial's `validate_options` sentence and named its `FileNotFoundError` and `IsADirectoryError` cases.

`python scripts/devops.py check` (exit 0):

```text
All checks passed!
[... 2 lines omitted ...]
183 files already formatted
[... 25 lines omitted ...]
1319 passed, 10 skipped, 181 subtests passed in 15.81s
[... 16 lines omitted ...]
======================= 198 passed, 3 skipped in 54.78s =======================
[... 346 lines omitted ...]
Successfully built support_python-3.5.0rc0.tar.gz and support_python-3.5.0rc0-py3-none-any.whl
```

`python -m support_python.tools.lint_markdown check --offline docs README.md CHANGELOG.md` (exit 0):

```text
All 35 markdown files passed linting.
```
