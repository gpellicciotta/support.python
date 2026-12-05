from __future__ import annotations

import json
import os
import re
from pathlib import Path
import subprocess
import sys

import pytest

from support_python import player


def _sample_recording(*, video_name: str | None = None) -> dict:
    data = {
        "version": 2,
        "title": "Service health check",
        "start-time": "2026-12-03T10:00:00Z",
        "passed": True,
        "duration": 5.5,
        "steps": [
            {
                "title": "Check CLI status",
                "narration": "Run the CLI status command.",
                "kind": "cli",
                "start-time": "2026-12-03T10:00:00Z",
                "offset": 0.0,
                "duration": 0.4,
                "playback-offset": 0.0,
                "output": '$ tool status\n{"ready": true}\n</script><script>alert(1)</script>\n',
                "exit-code": 0,
                "passed": True,
            },
            {
                "title": "Fetch REST endpoint",
                "narration": "Query the JSON health endpoint.",
                "kind": "rest",
                "start-time": "2026-12-03T10:00:02Z",
                "offset": 2.4,
                "duration": 0.6,
                "playback-offset": 1.4,
                "output": '{"status":"ok","count":3}',
                "status": 200,
                "headers": [["Content-Type", "application/json"], ["Cache-Control", "no-store"]],
                "passed": True,
            },
            {
                "title": "Open dashboard",
                "narration": "Verify the web dashboard loads.",
                "kind": "web",
                "start-time": "2026-12-03T10:00:03Z",
                "offset": 3.0,
                "duration": 0.8,
                "playback-offset": 2.0,
                "video-offset": 0.0,
                "output": "Dashboard Ready",
                "passed": True,
            },
        ],
        "gaps": [
            {
                "offset": 0.4,
                "duration": 2.0,
                "playback-offset": 0.4,
                "playback-duration": 1.0,
            }
        ],
    }
    if video_name:
        data["video"] = video_name
    return data


_V1_KEYS = {
    "start-time": "started_at",
    "exit-code": "exit_code",
    "request-body": "request_body",
    "video-offset": "video_offset",
    "playback-offset": "playback_offset",
    "playback-duration": "playback_duration",
}
_V1_TIMES = {
    "2026-12-03T10:00:00Z": "2026-12-03T10:00:00.250000+00:00",
    "2026-12-03T10:00:02Z": "2026-12-03T11:00:02.400000+01:00",
    "2026-12-03T10:00:03Z": "2026-12-03T10:00:03+00:00",
}


def _as_version_1(data: dict) -> dict:
    """Return the version 1 form of a version 2 recording, with microsecond and offset start times."""

    def convert(item: dict) -> dict:
        return {
            _V1_KEYS.get(key, key): _V1_TIMES.get(value, value) if key == "start-time" else value for key, value in item.items()
        }

    old = convert(data)
    old["version"] = 1
    old["steps"] = [convert(step) for step in data["steps"]]
    old["gaps"] = [convert(gap) for gap in data["gaps"]]
    return old


def _embedded_recording(html: str) -> dict:
    """Return the recording JSON a rendered player page embeds."""
    match = re.search(r'<script id="recording-data" type="application/json">(.*?)</script>', html, re.S)
    assert match, "embedded recording not found"
    return json.loads(match.group(1))


def test_render_recording_is_self_contained_and_escapes_script_tags():
    data = _sample_recording()
    data["title"] = "Service __RECORDING_JSON__ check"
    html = player.render_recording(data)
    assert html.startswith("<!DOCTYPE html>")
    assert "<title>Service __RECORDING_JSON__ check</title>" in html
    assert "https://" not in html
    assert "http://" not in html
    assert "--color-bg" in html
    assert 'data-theme="dark"' in html
    assert "prefers-color-scheme" in html
    assert "prefers-reduced-motion" in html
    assert "</script><script>alert(1)</script>" not in html


def test_render_recording_upgrades_version_1_keys_and_start_times():
    html = player.render_recording(_as_version_1(_sample_recording()))
    assert _embedded_recording(html) == _sample_recording()


def test_render_recording_keeps_version_2_recordings_unchanged():
    data = _sample_recording()
    data["steps"][1]["request-body"] = '{"name": "demo"}'
    assert _embedded_recording(player.render_recording(data)) == data


def test_player_script_reads_only_version_2_keys():
    for key in ("started_at", "exit_code", "request_body", "video_offset", "playback_offset", "playback_duration"):
        assert key not in player._HTML_TEMPLATE, key


def test_render_recording_embeds_video_when_present(tmp_path):
    video = tmp_path / "clip.webm"
    video.write_bytes(b"WEBM_FAKE_BYTES")
    html = player.render_recording(_sample_recording(video_name="clip.webm"), video_path=video)
    assert "data:video/webm;base64," in html


def test_render_recording_file_writes_html_and_validates_paths(tmp_path):
    rec_path = tmp_path / "demo.json"
    rec_path.write_text(json.dumps(_sample_recording()), encoding="utf-8")
    out_path = tmp_path / "demo.html"

    summary = player.render_recording_file(rec_path, out_path)
    assert summary["steps"] == 3
    assert summary["title"] == "Service health check"
    assert out_path.is_file()
    assert "Service health check" in out_path.read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="differ"):
        player.render_recording_file(rec_path, rec_path)


def test_cli_record_session_render(tmp_path, monkeypatch):
    rec_path = tmp_path / "session.json"
    rec_path.write_text(json.dumps(_sample_recording()), encoding="utf-8")
    out_path = tmp_path / "player.html"
    src = Path(player.__file__).resolve().parents[1]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(src), *sys.path]))

    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "support_python.tools.record_session",
            "render",
            str(rec_path),
            "-o",
            str(out_path),
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=30,
    )
    assert run.returncode == 0, run.stderr + run.stdout
    payload = json.loads(run.stdout)
    assert payload["steps"] == 3
    assert out_path.is_file()


def test_cli_record_session_render_rejects_same_path(tmp_path, monkeypatch):
    rec_path = tmp_path / "session.json"
    rec_path.write_text(json.dumps(_sample_recording()), encoding="utf-8")
    src = Path(player.__file__).resolve().parents[1]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(src), *sys.path]))

    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "support_python.tools.record_session",
            "render",
            str(rec_path),
            "-o",
            str(rec_path),
        ],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=30,
    )
    assert run.returncode == 2


def test_cli_record_session_render_error_exit_codes(tmp_path, monkeypatch):
    src = Path(player.__file__).resolve().parents[1]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(src), *sys.path]))

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{bad", encoding="utf-8")
    run_bad = subprocess.run(
        [sys.executable, "-m", "support_python.tools.record_session", "render", str(bad_json)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=30,
    )
    assert run_bad.returncode == 1
    assert "Could not read the recording" in run_bad.stderr

    missing = tmp_path / "missing.json"
    run_missing = subprocess.run(
        [sys.executable, "-m", "support_python.tools.record_session", "render", str(missing)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=30,
    )
    assert run_missing.returncode == 1

    non_object = tmp_path / "array.json"
    non_object.write_text("[]", encoding="utf-8")
    run_array = subprocess.run(
        [sys.executable, "-m", "support_python.tools.record_session", "render", str(non_object)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=30,
    )
    assert run_array.returncode == 2


@pytest.mark.slow
@pytest.mark.parametrize("version", [1, 2])
def test_offline_player_controls_themes_and_accessibility(tmp_path, version):
    playwright = pytest.importorskip("playwright.sync_api")
    html_path = tmp_path / "player.html"
    data = _sample_recording() if version == 2 else _as_version_1(_sample_recording())
    player.render_recording_file(
        _write_recording(tmp_path, data),
        html_path,
    )

    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []

    with playwright.sync_playwright() as pw, pw.chromium.launch() as browser:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))
        page.on("requestfailed", lambda req: failed_requests.append(req.url))

        page.goto(html_path.as_uri())
        page.wait_for_load_state("domcontentloaded")

        # Initial state: t=0 at Step 1 (CLI)
        assert "Run the CLI status command." in page.locator("#narration-caption").inner_text()
        assert page.locator("#terminal-output").is_visible()
        assert page.locator("#time-readout").inner_text().startswith("0.0s")

        # Speed up so Step/Play transitions finish quickly
        page.locator("#speed-select").select_option("4")

        # Step runs through Step 1 (CLI) and pauses at end of Step 1
        page.locator("#btn-step").click()
        page.wait_for_function("() => document.getElementById('btn-play').getAttribute('aria-pressed') === 'false'", timeout=3000)
        assert "ready" in page.locator("#terminal-output").inner_text()
        assert page.locator("#cli-exit-badge").text_content() == "exit 0"
        assert page.locator("#recording-meta").text_content().endswith(" · 2026-12-03T10:00:00Z")

        # Step runs through gap and REST step (Step 2) and pauses
        page.keyboard.press("n")
        page.wait_for_selector("#gap-card:not([hidden])", timeout=3000)
        page.wait_for_function("() => document.getElementById('btn-play').getAttribute('aria-pressed') === 'false'", timeout=3000)
        assert "Query the JSON health endpoint." in page.locator("#narration-caption").inner_text()
        assert page.locator("#rest-panel").is_visible()
        assert "200" in page.locator("#rest-status").inner_text()

        # Step runs to Web step (Step 3) and pauses
        page.keyboard.press("n")
        page.wait_for_function("() => document.getElementById('btn-play').getAttribute('aria-pressed') === 'false'", timeout=3000)
        assert "Verify the web dashboard loads." in page.locator("#narration-caption").inner_text()
        assert page.locator("#web-panel").is_visible()

        # Back to REST step (Step 2), then Step 1, then p at Step 1 rewinds to 0.0s
        page.keyboard.press("p")
        assert "Query the JSON health endpoint." in page.locator("#narration-caption").inner_text()
        page.keyboard.press("p")
        assert "Run the CLI status command." in page.locator("#narration-caption").inner_text()
        page.keyboard.press("p")
        assert page.locator("#time-readout").inner_text().startswith("0.0s")

        # Play through gap, then Home rewinds to 0.0s
        page.locator("#btn-play").click()
        page.wait_for_selector("#gap-card:not([hidden])", timeout=3000)
        page.keyboard.press("Home")
        assert page.locator("#time-readout").inner_text().startswith("0.0s")
        assert page.locator("#btn-play").get_attribute("aria-pressed") == "false"

        # Theme switching & responsive overflow checks
        for theme in ("light", "dark"):
            page.locator(f'button[data-theme-choice="{theme}"]').click()
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == theme
            for width, height in ((1440, 900), (390, 844)):
                page.set_viewport_size({"width": width, "height": height})
                overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
                assert not overflow, f"Horizontal overflow in {theme} at {width}x{height}"

    assert not console_errors, f"Console errors: {console_errors}"
    assert not page_errors, f"Page errors: {page_errors}"
    assert not failed_requests, f"Failed requests: {failed_requests}"


def _write_recording(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "recording.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.mark.slow
def test_offline_player_syncs_embedded_webm_during_play(tmp_path):
    playwright = pytest.importorskip("playwright.sync_api")
    video_dir = tmp_path / "vid"
    video_dir.mkdir()

    with playwright.sync_playwright() as pw, pw.chromium.launch() as browser:
        context = browser.new_context(record_video_dir=str(video_dir))
        rec_page = context.new_page()
        rec_page.set_content("<main><h1>Recorded Web Step</h1></main>")
        rec_page.wait_for_timeout(1200)
        video_obj = rec_page.video
        context.close()
        webm_path = Path(video_obj.path())

        rec = {
            "version": 2,
            "title": "CLI then Web",
            "start-time": "2026-12-03T10:00:00Z",
            "passed": True,
            "duration": 1.4,
            "video": webm_path.name,
            "steps": [
                {
                    "title": "Run CLI",
                    "narration": "First CLI step.",
                    "kind": "cli",
                    "offset": 0.0,
                    "duration": 0.25,
                    "playback-offset": 0.0,
                    "output": "ok\n",
                    "exit-code": 0,
                    "passed": True,
                },
                {
                    "title": "Open Web",
                    "narration": "Second web step.",
                    "kind": "web",
                    "offset": 0.25,
                    "duration": 1.15,
                    "playback-offset": 0.25,
                    "video-offset": 0.0,
                    "output": "",
                    "passed": True,
                },
            ],
            "gaps": [],
        }
        rec_path = tmp_path / "rec.json"
        rec_path.write_text(json.dumps(rec), encoding="utf-8")
        webm_target = tmp_path / webm_path.name
        webm_path.replace(webm_target)
        html_path = tmp_path / "player.html"
        player.render_recording_file(rec_path, html_path)

        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto(html_path.as_uri())
        page.wait_for_load_state("domcontentloaded")
        page.locator("#btn-play").click()
        page.wait_for_function(
            "() => { const v = document.getElementById('web-video'); return v && !v.paused && v.currentTime > 0.05; }",
            timeout=5000,
        )
        page.keyboard.press("Home")
        assert page.evaluate("document.getElementById('web-video').paused") is True


def test_player_shows_prompt_lines_scrolls_and_keeps_controls_on_top():
    data = _sample_recording()
    data["steps"][0]["command"] = "tool status --verbose"
    html = player.render_recording(data)
    assert '<option value="0.5" selected>0.5x</option>' in html
    assert "speed: 0.5," in html
    assert html.index('class="controls-bar"') < html.index('class="workspace"')
    assert "position: sticky" in html.split(".controls-bar {", 1)[1].split("}", 1)[0]
    terminal = html.split(".terminal-frame {", 1)[1].split("}", 1)[0]
    assert "max-height" in terminal and "overflow-y: auto" in terminal
    history = html.split(".terminal-history {", 1)[1].split("}", 1)[0]
    assert "white-space: pre-wrap" in history
    assert '"$ " + ' in html
    assert '"# " + steps[p].title' not in html


def test_rest_card_shows_the_request_and_holds_the_response_until_the_step_ends():
    html = player.render_recording(_sample_recording())
    assert 'id="rest-request-line"' in html and 'id="rest-request-body"' in html
    assert 'id="rest-response-wait"' in html
    assert "restResponseContent.hidden = progress < 0.99;" in html
    names = html.split(".headers-table th {", 1)[1].split("}", 1)[0]
    assert "white-space: nowrap" in names


def test_web_panel_has_no_duplicate_step_markers():
    html = player.render_recording(_sample_recording(video_name="clip.webm"))
    assert "web-marker" not in html
