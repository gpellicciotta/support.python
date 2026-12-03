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
