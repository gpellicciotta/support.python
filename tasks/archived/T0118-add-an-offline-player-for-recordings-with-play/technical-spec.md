### Declared Files
- src/support_python/player.py
- src/support_python/tools/record_session.py
- tests/test_player.py
- docs/specs/cli-spec.md
- docs/specs/scenario-recording.md

### Tests
- Unit: `tests/test_player.py` verifies `render_recording` produces a self-contained HTML document with embedded recording JSON, theme tokens, CLI/REST/web/gap views, and no external network URLs, plus `record-session render` CLI exit codes (0, 1, 2) and JSON output.
- Integration: `tests/test_player.py` `@pytest.mark.slow` Playwright tests open the rendered HTML from disk (`file://`) in Chromium, verify Play/Pause/Step/Back/Home/speed/chapter/shortcut controls, gap waiting card, embedded WebM playback sync, zero console/page errors, and zero horizontal overflow in light and dark themes.

Completion check: `.venv/bin/python scripts/devops.py check`
Size estimate: 3 files, 80 lines
