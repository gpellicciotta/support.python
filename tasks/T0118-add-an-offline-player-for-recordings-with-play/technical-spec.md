### Declared Files
- src/support_python/player.py
- src/support_python/tools/record_session.py
- tests/test_player.py
- docs/specs/cli-spec.md
- docs/specs/scenario-recording.md

### Tests
- Unit: `tests/test_player.py` verifies `render_recording` produces a self-contained HTML document with embedded recording JSON, theme tokens, CLI/REST/web/gap views, and no external network URLs, plus `record-session render` CLI exit codes and JSON output.
- Integration: `tests/test_player.py` `@pytest.mark.slow` Playwright test opens the rendered HTML from disk (`file://`) in Chromium, verifies Play/Pause/Step/Back/speed/chapter/shortcut controls, gap waiting card, zero console/page errors, zero horizontal overflow, and captures light and dark theme screenshots.

Completion check: `.venv/bin/python -m pytest tests/test_player.py && .venv/bin/python -m pytest -m slow tests/test_player.py`
Size estimate: 3 files, 80 lines
