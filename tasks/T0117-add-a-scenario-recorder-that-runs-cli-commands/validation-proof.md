# Validation Proof

## Walkthrough & Validation
### Failing-first recorder tests
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m pytest -n 0 -q tests/test_recording.py` exited with code 2.

```text

==================================== ERRORS ====================================
___________________ ERROR collecting tests/test_recording.py ___________________
ImportError while importing test module '/mnt/dev-volume/Dev-Projects/support.python/.plan/work/T0117-add-a-scenario-recorder-that-runs-cli-commands/tests/test_recording.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/home/dev/.local/share/uv/python/cpython-3.15.2-linux-x86_64-gnu/lib/python3.15/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_recording.py:13: in <module>
    from support_python import recording
E   ImportError: cannot import name 'recording' from 'support_python' (/mnt/dev-volume/Dev-Projects/support.python/.plan/work/T0117-add-a-scenario-recorder-that-runs-cli-commands/src/support_python/__init__.py)
=========================== short test summary info ============================
ERROR tests/test_recording.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.21s
```

### Fast suite
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m pytest -n 4 -q` exited with code 0.

```text
bringing up nodes...
bringing up nodes...

........................................................................ [  5%]
...............................u.uu.u.......................uuuuuuuuu.uu [  9%]
....uu.................................................................. [ 15%]
..................u.u.u.u.....................u.uu...................... [ 20%]
..................u.u...................uuu....uuu.uuuuuu.uu.uu.......s. [ 24%]
s...........................uuu...uuuuuuuu..uu..uuuuuuuu................ [ 28%]
....................................uuu...............uu................ [ 33%]
........................................uuuu....uuuuu................... [ 38%]
........................................................................ [ 43%]
..uu..........................................................u...u..... [ 48%]
.u.u...u.uu..uu.uu.............uu....uuuu............................... [ 53%]
..........................................s.............uuu......uuu.... [ 58%]
..uuu.............................................................uuuuu. [ 63%]
..uu..uuuu.uu...........................s.........su.u.................. [ 67%]
........................................................................ [ 73%]
...........................uuuu....uu..uuu......uu...................... [ 77%]
.........u...u..u.............uuuu........uuu..uuuuuu..........u...uu..s [ 82%]
s.ss....uuuuu.............................................uuuu.......... [ 86%]
..........................uuuu.......................................... [ 92%]
.uuuuuu.......u...........u....uuu......u.u..........................uu. [ 96%]
..............................................uuu.                       [100%]
1300 passed, 9 skipped, 181 subtests passed in 5.05s
```

### Real terminal, HTTP, and Chromium scenario
Command `PLAYWRIGHT_BROWSERS_PATH=/home/dev/.cache/ms-playwright PYTHONPATH=.venv/recording-test /mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m pytest -n 0 -q -m slow --timeout=120 tests/test_recording.py` exited with code 0.

```text
.                                                                        [100%]
1 passed, 7 deselected in 1.37s
```

### Ruff lint
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/ruff check .` exited with code 0.

```text
All checks passed!
```

### Ruff format
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/ruff format --check .` exited with code 0.

```text
179 files already formatted
```

### Markdown lint
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/lint-markdown check --offline AGENTS.md CHANGELOG.md README.md docs/index.md docs/specs/cli-spec.md docs/specs/scenario-recording.md` exited with code 0.

```text
All 6 markdown files passed linting.
```

### Source and wheel build
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m build -o .venv/recording-dist > .venv/recording-build.log 2>&1` exited with code 0.

```text
[... 331 lines omitted ...]
adding 'support_python-3.3.5rc0.dist-info/METADATA'
adding 'support_python-3.3.5rc0.dist-info/WHEEL'
adding 'support_python-3.3.5rc0.dist-info/entry_points.txt'
adding 'support_python-3.3.5rc0.dist-info/top_level.txt'
adding 'support_python-3.3.5rc0.dist-info/RECORD'
removing build/bdist.linux-x86_64/wheel
Successfully built support_python-3.3.5rc0.tar.gz and support_python-3.3.5rc0-py3-none-any.whl
```

### Installed console entry point
Command `PYTHONPATH=.venv/recording-wheel .venv/recording-wheel/bin/record-session record .venv/recording-smoke.md --output .venv/recording-smoke.json --format json` exited with code 0.

```text
{
  "version": 1,
  "title": "Installed CLI",
  "started_at": "2026-12-03T09:15:18.296722+00:00",
  "passed": true,
  "duration": 0.0032673260429874063,
  "steps": [
    {
      "title": "Run a command",
      "narration": "Read the subprocess output.",
      "kind": "cli",
      "started_at": "2026-12-03T09:15:18.296821+00:00",
      "offset": 7.890048436820507e-06,
      "output": "hello",
      "exit_code": 0,
      "duration": 0.0032594359945505857,
      "passed": true,
      "playback_offset": 7.890048436820507e-06
    }
  ],
  "gaps": []
}
```

### Installed console dry run
Command `PYTHONPATH=.venv/recording-wheel .venv/recording-wheel/bin/record-session record .venv/recording-smoke.md --output .venv/recording-dry.json --dry-run --format json` exited with code 0.

```text
{
  "steps": [
    "cli"
  ]
}
```

### Round 1 regressions before repair
Command `PLAYWRIGHT_BROWSERS_PATH=/home/dev/.cache/ms-playwright PYTHONPATH=.venv/recording-test /mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m pytest -n 0 -q -m 'slow or not slow' tests/test_recording.py` exited with code 1.

```text
.......FF                                                                [100%]
=================================== FAILURES ===================================
_________ test_redaction_handles_overlapping_literals_and_quoted_paths _________

    def test_redaction_handles_overlapping_literals_and_quoted_paths():
        import re
    
        text = r'''alpha example.test omega "/home/demo/Private Folder/report.txt" "C:\Private Folder\report.txt"'''
        result = recording._redact_text(text, re.compile("alpha example[.]test omega"))
>       assert result == '[redacted] "[redacted]" "[redacted]"'
E       assert 'alpha [redac...\\[redacted]"' == '[redacted] "... "[redacted]"'
E         
E         - [redacted] "[redacted]" "[redacted]"
E         + alpha [redacted] omega "[redacted] Folder/[redacted]" "[redacted] Folder\[redacted]"

tests/test_recording.py:130: AssertionError
_______________ test_cli_records_real_terminal_http_and_browser ________________
[... 61 lines omitted ...]
        assert run.returncode == 0, run.stderr + run.stdout
        result = json.loads(target.read_text(encoding="utf-8"))
        assert json.loads(run.stdout) == result
        assert [step["kind"] for step in result["steps"]] == ["cli", "rest", "web", "web", "cli", "web"]
        assert result["steps"][-1]["output"] == "Done"
        assert result["steps"][-1]["video_offset"] > result["steps"][2]["video_offset"] >= 0
        video_path = tmp_path / result["video"]
        assert video_path.read_bytes().startswith(b"\x1a\x45\xdf\xa3")
        masked, visible = _video_pixels(video_path, result["steps"][-1]["video_offset"] - 0.2)
>       assert min(masked[:3]) > 220, masked
E       AssertionError: [255, 3, 12, 255]
E       assert 3 > 220
E        +  where 3 = min([255, 3, 12])

tests/test_recording.py:225: AssertionError
----------------------------- Captured stderr call -----------------------------
127.0.0.1 - - [03/Dec/2026 09:56:14] "GET /status HTTP/1.1" 200 -
127.0.0.1 - - [03/Dec/2026 09:56:15] "GET / HTTP/1.1" 200 -
=========================== short test summary info ============================
FAILED tests/test_recording.py::test_redaction_handles_overlapping_literals_and_quoted_paths
FAILED tests/test_recording.py::test_cli_records_real_terminal_http_and_browser
2 failed, 7 passed in 3.31s
```

### Round 1 regressions and WebM frame verification
Command `PLAYWRIGHT_BROWSERS_PATH=/home/dev/.cache/ms-playwright PYTHONPATH=.venv/recording-test /mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m pytest -n 0 -q -m 'slow or not slow' tests/test_recording.py` exited with code 0.

```text
.........                                                                [100%]
9 passed in 3.22s
```

### Round 1 fast suite
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m pytest -n 4 -q` exited with code 0.

```text
bringing up nodes...
bringing up nodes...

.......................................uu............................uu. [  5%]
..............................uu...uuu.u.....uu......................... [ 10%]
.........................u.uu.uu........uuu.u.....................uuu... [ 14%]
..........................................uu.......................uu... [ 19%]
...........s..s..............................uuu..uuuuuuuu..uu....uuuuuu [ 23%]
uu...................................................................... [ 29%]
..u.uuu.............................u.u.uuu...........................uu [ 33%]
u..uuu.uuuuuu.uu.uu..........................uuu........................ [ 38%]
........uu.............................................................. [ 43%]
......u.u.....uu...uuu...u.u..uu.............uu....uuuu................. [ 47%]
.......................................uuu....uuu......uuu.............. [ 52%]
..................s..................................................... [ 57%]
........................................................................ [ 63%]
.......................................uuuuu..........u.u....uuuu.uu.... [ 67%]
.....................uuuuuuuu........uu................................. [ 72%]
............uu.uu..uu..uuu......uu....................uuu............... [ 77%]
...............ssss.....................................s..............s [ 82%]
............................................uuuu...................u.... [ 87%]
......u....................uuuu.....................uuuuuu.............u [ 92%]
u.................................uuu.....................u.uu.........u [ 97%]
u...........................uuuu....uuu..uuuuuu....                      [100%]
1301 passed, 9 skipped, 181 subtests passed in 4.29s
```

### Round 1 Ruff lint
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/ruff check .` exited with code 0.

```text
All checks passed!
```

### Round 1 Ruff format
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/ruff format --check .` exited with code 0.

```text
179 files already formatted
```

### Round 1 Markdown lint
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/lint-markdown check --offline CHANGELOG.md docs/specs/scenario-recording.md` exited with code 0.

```text
All 2 markdown files passed linting.
```

### Round 1 package build
Command `/mnt/dev-volume/Dev-Projects/support.python/.venv/bin/python -m build -o .venv/recording-dist > .venv/recording-review-build.log 2>&1` exited with code 0.

```text
[... 331 lines omitted ...]
adding 'support_python-3.3.5rc0.dist-info/METADATA'
adding 'support_python-3.3.5rc0.dist-info/WHEEL'
adding 'support_python-3.3.5rc0.dist-info/entry_points.txt'
adding 'support_python-3.3.5rc0.dist-info/top_level.txt'
adding 'support_python-3.3.5rc0.dist-info/RECORD'
removing build/bdist.linux-x86_64/wheel
Successfully built support_python-3.3.5rc0.tar.gz and support_python-3.3.5rc0-py3-none-any.whl
```

### Round 1 plan task validation
Command `plan tasks validate /mnt/dev-volume/Dev-Projects/support.python/.plan/tasks/T0117-add-a-scenario-recorder-that-runs-cli-commands.md` exited with code 0.

```text
All 1 task file passed validation.
```
