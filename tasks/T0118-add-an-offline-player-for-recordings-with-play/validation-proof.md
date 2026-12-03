## Walkthrough & Validation

### Summary of Changes
- Added [player.py](../../../src/support_python/player.py) to render any JSON recording as a self-contained offline HTML player with CLI terminal, REST request/response cards with progress, Web video with step markers, waiting gap cards, Play/Pause/Step/Back/speed/chapter controls, narration captions, keyboard shortcuts, and light/dark/system themes.
- Added the `render` action to [record_session.py](../../../src/support_python/tools/record_session.py).
- Added unit and Playwright browser tests in [test_player.py](../../../tests/test_player.py).
- Updated [cli-spec.md](../../../docs/specs/cli-spec.md), [scenario-recording.md](../../../docs/specs/scenario-recording.md), and [CHANGELOG.md](../../../CHANGELOG.md).

### Visual Verification
- Light theme: [player-light.png](player-light.png)
- Dark theme: [player-dark.png](player-dark.png)

### Verification Output

Command: `.venv/bin/ruff check src tests` (exit code: 0)
```text
All checks passed!
```

Command: `.venv/bin/lint-markdown check --offline docs/specs/cli-spec.md docs/specs/scenario-recording.md CHANGELOG.md` (exit code: 0)
```text
All 3 markdown files passed linting.
```

Command: `.venv/bin/python -m pytest` (exit code: 0)
```text
[... 27 lines omitted ...]
........................................................................ [ 82%]
........................................................................ [ 87%]
........................................................................ [ 93%]
........................................................................ [ 98%]
...................                                                      [100%]
======================= 1306 passed, 9 skipped in 3.51s ========================
```

Command: `PLAYWRIGHT_BROWSERS_PATH=/home/dev/.cache/ms-playwright .venv/bin/python -m pytest -m slow tests/test_player.py` (exit code: 0)
```text
[... 22 lines omitted ...]
12 workers [1 item]      
.                                                                        [100%]
============================== 1 passed in 2.27s ===============================
```
