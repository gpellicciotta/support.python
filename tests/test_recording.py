from __future__ import annotations

from base64 import b64encode

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from threading import Thread
import time

import pytest

from support_python import recording


def snake_case_keys(value):
    """Return every object key in a recording that contains an underscore."""
    if isinstance(value, dict):
        return [key for key in value if "_" in key] + [key for item in value.values() for key in snake_case_keys(item)]
    if isinstance(value, list):
        return [key for item in value for key in snake_case_keys(item)]
    return []


def scenario(tmp_path, *actions):
    source = tmp_path / "scenario.md"
    source.write_text(
        "# Demo\n\n"
        + "\n".join(f"## Step {i}\nNarration.\n```json\n{json.dumps(action)}\n```\n" for i, action in enumerate(actions)),
        encoding="utf-8",
    )
    return source


def test_validates_entire_scenario_before_execution(tmp_path):
    source = scenario(tmp_path, {"cli": ["touch", "marker"]}, {"cli": ["echo"], "web": {}})
    with pytest.raises(recording.ScenarioError, match="step 2"):
        recording.record_scenario(source, tmp_path / "out.json")
    assert not (tmp_path / "marker").exists()


@pytest.mark.skipif(os.name != "posix", reason="POSIX pseudo-terminal")
def test_cli_terminal_expectations_redaction_and_gaps(tmp_path):
    command = "import json, os, time; time.sleep(.15); print(json.dumps({'tty': os.isatty(1), 'password': 'secret'}))"
    source = scenario(tmp_path, {"cli": [sys.executable, "-c", command], "expect": {"json": {"/tty": True, "/password": "secret"}}})
    result = recording.record_scenario(source, tmp_path / "out.json", gap_threshold=0.03)
    assert result["passed"]
    assert result["steps"][0]["exit-code"] == 0
    assert "secret" not in result["steps"][0]["output"]
    assert "[redacted]" in result["steps"][0]["output"]
    assert result["gaps"][0]["duration"] > result["gaps"][0]["playback-duration"] == 0.03


@pytest.mark.skipif(os.name != "posix", reason="POSIX pseudo-terminal")
def test_failed_expectation_records_step_and_halts(tmp_path):
    source = scenario(tmp_path, {"cli": [sys.executable, "-c", "raise SystemExit(4)"]}, {"cli": ["touch", "marker"]})
    target = tmp_path / "out.json"
    result = recording.record_scenario(source, target)
    assert json.loads(target.read_text(encoding="utf-8")) == result
    assert not result["passed"]
    assert len(result["steps"]) == 1
    assert result["steps"][0]["exit-code"] == 4
    assert not (tmp_path / "marker").exists()


@pytest.mark.skipif(os.name != "posix", reason="POSIX pseudo-terminal")
def test_redaction_applies_to_prior_steps_and_preserves_json(tmp_path):
    payload = {
        "host": "https://internal.example.test/status",
        "path": "/srv/project/file",
        "auth": "Bearer private",
        "tag": "hidden",
    }
    source = scenario(
        tmp_path,
        {"cli": [sys.executable, "-c", f"print({json.dumps(payload)!r})"]},
        {"cli": [sys.executable, "-c", "pass"], "redact": ["hidden"]},
    )
    result = recording.record_scenario(source, tmp_path / "out.json")
    assert json.loads(result["steps"][0]["output"]) == {
        "host": "https://[redacted]/status",
        "path": "[redacted]",
        "auth": "Bearer [redacted]",
        "tag": "[redacted]",
    }


@pytest.mark.skipif(os.name != "posix", reason="POSIX pseudo-terminal")
def test_cli_timeout_preserves_partial_output(tmp_path):
    source = scenario(tmp_path, {"cli": [sys.executable, "-c", "import time; print('started', flush=True); time.sleep(10)"]})
    result = recording.record_scenario(source, tmp_path / "out.json", timeout=0.5)
    assert not result["passed"]
    assert result["steps"][0]["error"] == "command timed out"
    assert result["steps"][0]["output"] == "started\n"


def test_rest_adapter_records_http_error_response(monkeypatch, tmp_path):
    from io import BytesIO
    from urllib.error import HTTPError

    class Opener:
        def open(self, request, timeout):
            assert request.get_method() == "POST"
            assert json.loads(request.data) == {"sent": True}
            raise HTTPError(request.full_url, 409, "Conflict", {"Set-Cookie": "sid=hidden"}, BytesIO(b'{"exists":true}'))

    monkeypatch.setattr(recording, "build_opener", lambda *_: Opener())
    source = scenario(
        tmp_path,
        {
            "rest": {"method": "POST", "url": "http://example.test/", "json": {"sent": True}},
            "expect": {"status": 409, "json": {"/exists": True}},
        },
    )
    result = recording.record_scenario(source, tmp_path / "out.json")
    assert result["passed"]
    assert result["steps"][0]["headers"] == [["Set-Cookie", "[redacted]"]]


def test_web_dispatch_uses_locator():
    class Page:
        def locator(self, selector):
            assert selector == "h1"
            return self

        def inner_text(self):
            return '{"ready":true}'

    assert recording._run_web(Page(), {"action": "text", "selector": "h1"}) == {"output": '{"ready":true}'}


def test_redaction_handles_overlapping_literals_and_quoted_paths():
    import re

    text = r'''alpha example.test omega "/home/demo/Private Folder/report.txt" "C:\Private Folder\report.txt"'''
    result = recording._redact_text(text, re.compile("alpha example[.]test omega"))
    assert result == '[redacted] "[redacted]" "[redacted]"'


def _video_pixels(video_path, offset):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        page = browser.new_page()
        return page.evaluate(
            """async ([data, offset]) => {
                const video = document.createElement('video');
                video.src = 'data:video/webm;base64,' + data;
                await new Promise((resolve, reject) => {
                    video.onloadeddata = resolve;
                    video.onerror = reject;
                });
                video.currentTime = offset;
                await new Promise(resolve => { video.onseeked = resolve; });
                const canvas = document.createElement('canvas');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                const context = canvas.getContext('2d');
                context.drawImage(video, 0, 0);
                return [20, 100].map(x => Array.from(context.getImageData(x, 20, 1, 1).data));
            }""",
            [b64encode(video_path.read_bytes()).decode("ascii"), offset],
        )


@pytest.mark.slow
@pytest.mark.skipif(os.name != "posix", reason="POSIX pseudo-terminal")
def test_cli_records_real_terminal_http_and_browser(tmp_path, monkeypatch):
    pytest.importorskip("playwright.sync_api")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = (
                b'{"ready":true}'
                if self.path == "/status"
                else b"""
                <div style="position:fixed;inset:0;background:white"></div>
                <div id="secret" style="position:fixed;left:0;top:0;width:90px;height:60px;background:red"></div>
                <div style="position:fixed;left:90px;top:0;width:120px;height:60px;background:lime"></div>
                <button style="position:fixed;top:80px"
                    onclick="this.innerText='Done'; secret.innerHTML='<span>alpha </span><span>example.test omega</span>'">
                    Start
                </button>"""
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json" if self.path == "/status" else "text/html")
            self.end_headers()
            self.wfile.write(body)

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        source = scenario(
            tmp_path,
            {"cli": [sys.executable, "-c", "print('hello')"]},
            {"rest": {"method": "GET", "url": f"{url}/status"}, "expect": {"json": {"/ready": True}}},
            {"web": {"action": "goto", "url": url}},
            {"web": {"action": "click", "selector": "button"}},
            {"cli": [sys.executable, "-c", "import time; time.sleep(0.5)"], "redact": ["alpha example.test omega"]},
            {"web": {"action": "text", "selector": "button"}},
        )
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            target = tmp_path / "out.json"
            src = Path(recording.__file__).resolve().parents[1]
            monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(src), *sys.path]))
            run = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "support_python.tools.record_session",
                    "record",
                    str(source),
                    "--output",
                    str(target),
                    "--format",
                    "json",
                ],
                capture_output=True,
                text=True,
                cwd=tmp_path,
                timeout=60,
            )
        finally:
            server.shutdown()
            thread.join()
    assert run.returncode == 0, run.stderr + run.stdout
    result = json.loads(target.read_text(encoding="utf-8"))
    assert json.loads(run.stdout) == result
    assert [step["kind"] for step in result["steps"]] == ["cli", "rest", "web", "web", "cli", "web"]
    assert result["steps"][-1]["output"] == "Done"
    assert result["steps"][-1]["video-offset"] > result["steps"][2]["video-offset"] >= 0
    video_path = tmp_path / result["video"]
    assert video_path.read_bytes().startswith(b"\x1a\x45\xdf\xa3")
    masked, visible = _video_pixels(video_path, result["steps"][-1]["video-offset"] - 0.2)
    assert min(masked[:3]) > 220, masked
    assert visible[0] < 30 and visible[1] > 220 and visible[2] < 30, visible


def test_redaction_keeps_file_names_packages_and_route_paths():
    text = (
        "program:cbl/CBACT01C.cbl com/example/carddemo/Coactupc.java com.example.carddemo "
        "AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS analysis-report.md GET /api/projects/{project-id}/snapshots"
    )
    assert recording._redact_text(text, None) == text


def test_redaction_hides_machine_paths_hosts_and_addresses():
    import socket

    host = socket.gethostname()
    text = f"/home/demo/work /tmp/run-1/a.zip /mnt/data/x C:\\Users\\demo\\x.txt localhost:8080 10.1.2.3 {host}"
    result = recording._redact_text(text, None)
    assert result == " ".join(["[redacted]"] * 5) + ":8080 [redacted] [redacted]"


@pytest.mark.skipif(os.name != "posix", reason="POSIX pseudo-terminal")
def test_cli_step_records_its_command(tmp_path):
    source = scenario(tmp_path, {"cli": [sys.executable, "-c", "print('hi there')"]})
    result = recording.record_scenario(source, tmp_path / "out.json")
    assert result["steps"][0]["command"].endswith("-c 'print('\"'\"'hi there'\"'\"')'")


def test_rest_step_records_its_method_and_url(monkeypatch, tmp_path):
    from io import BytesIO
    from urllib.error import HTTPError

    class Opener:
        def open(self, request, timeout):
            raise HTTPError(request.full_url, 404, "Not Found", {}, BytesIO(b"{}"))

    monkeypatch.setattr(recording, "build_opener", lambda *_: Opener())
    source = scenario(
        tmp_path,
        {"rest": {"method": "POST", "url": "http://127.0.0.1:8765/api/projects/7", "json": {"name": "demo", "password": "x"}}},
    )
    step = recording.record_scenario(source, tmp_path / "out.json")["steps"][0]
    assert step["method"] == "POST"
    assert step["url"] == "http://[redacted]/api/projects/7"
    assert json.loads(step["request-body"]) == {"name": "demo", "password": "[redacted]"}


def test_recording_writes_version_2_with_kebab_case_keys_and_utc_start_times(monkeypatch, tmp_path):
    from io import BytesIO
    from urllib.error import HTTPError

    class Opener:
        def open(self, request, timeout):
            time.sleep(0.1)
            raise HTTPError(request.full_url, 200, "OK", {}, BytesIO(b'{"ready": true}'))

    monkeypatch.setattr(recording, "build_opener", lambda *_: Opener())
    source = scenario(tmp_path, {"rest": {"method": "POST", "url": "http://example.test/", "json": {"go": True}}})
    target = tmp_path / "out.json"
    result = recording.record_scenario(source, target, gap_threshold=0.01)
    assert json.loads(target.read_text(encoding="utf-8")) == result
    assert result["version"] == 2
    assert snake_case_keys(result) == []
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", result["start-time"])
    step = result["steps"][0]
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", step["start-time"])
    assert {"playback-offset", "request-body"} <= step.keys()
    assert result["gaps"] and {"playback-offset", "playback-duration"} <= result["gaps"][0].keys()


def test_scenario_expectations_take_exit_code_in_kebab_case(tmp_path):
    accepted = scenario(tmp_path, {"cli": ["tool"], "expect": {"exit-code": 3}})
    assert recording.load_scenario(accepted)[1][0].expect == {"exit-code": 3}
    old = scenario(tmp_path, {"cli": ["tool"], "expect": {"exit_code": 3}})
    with pytest.raises(recording.ScenarioError, match="use 'exit-code' instead of 'exit_code'"):
        recording.load_scenario(old)
    wrong_type = scenario(tmp_path, {"cli": ["tool"], "expect": {"exit-code": "3"}})
    with pytest.raises(recording.ScenarioError, match="exit-code must be an integer"):
        recording.load_scenario(wrong_type)


@pytest.mark.slow
def test_record_session_records_and_renders_a_version_2_rest_scenario(tmp_path, monkeypatch):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ready": True, **SECRET_BODY}).encode("utf-8"))

        def log_message(self, *_):
            pass

    src = Path(recording.__file__).resolve().parents[1]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(src), *sys.path]))
    tool = [sys.executable, "-m", "support_python.tools.record_session"]
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        source = scenario(
            tmp_path, {"rest": {"method": "GET", "url": f"http://127.0.0.1:{server.server_port}/status"}, "expect": {"status": 200}}
        )
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            target = tmp_path / "out.json"
            run = subprocess.run(
                [*tool, "record", str(source), "--output", str(target), "--format", "json"],
                capture_output=True,
                text=True,
                cwd=tmp_path,
                timeout=60,
            )
        finally:
            server.shutdown()
            thread.join()
    assert run.returncode == 0, run.stderr + run.stdout
    result = json.loads(target.read_text(encoding="utf-8"))
    assert json.loads(run.stdout) == result
    assert result["version"] == 2 and snake_case_keys(result) == []
    assert result["start-time"].endswith("Z") and result["steps"][0]["start-time"].endswith("Z")
    assert json.loads(result["steps"][0]["output"]) == {"ready": True, **REDACTED_BODY}
    html_path = tmp_path / "out.html"
    render = subprocess.run(
        [*tool, "render", str(target), "--output", str(html_path), "--format", "json"],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        timeout=60,
    )
    assert render.returncode == 0, render.stderr + render.stdout
    assert json.loads(render.stdout)["steps"] == 1
    assert '"playback-offset"' in html_path.read_text(encoding="utf-8")


def test_redaction_keeps_numeric_values_of_secret_looking_keys():
    text = '{"tokens": 19836, "recognized_tokens": 19836, "recovered_tokens": 0, "token": "abc123", "api_key": 42.5}'
    result = recording._redact_text(text, None)
    assert '"tokens": 19836' in result and '"recognized_tokens": 19836' in result and '"recovered_tokens": 0' in result
    assert '"token": "[redacted]"' in result
    assert '"api_key": 42.5' in result


SECRET_BODY = {
    "csrf-token": "abc123",
    "session": {
        "api-key": None,
        "token": {"value": "x", "expires": 3600},
        "refresh_token": ["a", "b"],
        "tokens": 19836,
    },
    "secret": True,
    "home": "/home/dev/app",
    "note": "password=hunter2",
}
REDACTED_BODY = {
    "csrf-token": "[redacted]",
    "session": {"api-key": None, "token": "[redacted]", "refresh_token": "[redacted]", "tokens": 19836},
    "secret": True,
    "home": "[redacted]",
    "note": "password=[redacted]",
}


@pytest.mark.parametrize("indent", [None, 2])
def test_json_body_redaction_keeps_secrets_quoted_and_body_valid(indent):
    result = recording._redact_body(json.dumps(SECRET_BODY, indent=indent), None)
    assert json.loads(result) == REDACTED_BODY


def test_json_body_redaction_keeps_layout_line_endings_and_text():
    multi_line = json.dumps({"name": "café", "items": [1, 2]}, indent=2, ensure_ascii=False).replace("\n", "\r\n") + "\r\n"
    assert recording._redact_body(multi_line, None) == multi_line
    one_line = '{"name": "café", "items": [1, 2]}\n'
    assert recording._redact_body(one_line, None) == one_line
    assert recording._redact_body('  {"token": "abc"}  ', None) == '  {"token": "[redacted]"}  '
    assert recording._redact_body('{\r  "token": "abc"\r}\r', None) == '{\r  "token": "[redacted]"\r}\r'


def test_text_that_is_not_a_json_object_or_array_keeps_the_text_rules():
    assert recording._redact_body("42", None) == "42"
    assert recording._redact_body('"see /home/dev/app"', None) == '"see [redacted]"'
    assert recording._redact_body("token: abc, then {", None) == "token: [redacted], then {"


def test_rest_step_redacts_json_bodies_and_header_values_structurally(monkeypatch, tmp_path):
    class Response:
        code = 200
        headers = {"X-Debug": '{"token": {"id": 7}, "count": 2}', "Set-Cookie": "sid=hidden"}

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self):
            return json.dumps(SECRET_BODY).encode("utf-8")

    class Opener:
        def open(self, request, timeout):
            return Response()

    monkeypatch.setattr(recording, "build_opener", lambda *_: Opener())
    source = scenario(
        tmp_path,
        {"rest": {"method": "POST", "url": "http://example.test/", "json": {"api-key": {"id": "k"}, "count": 3}}},
    )
    step = recording.record_scenario(source, tmp_path / "out.json")["steps"][0]
    assert json.loads(step["output"]) == REDACTED_BODY
    assert json.loads(step["request-body"]) == {"api-key": "[redacted]", "count": 3}
    headers = dict(step["headers"])
    assert json.loads(headers["X-Debug"]) == {"token": "[redacted]", "count": 2}
    assert headers["Set-Cookie"] == "[redacted]"
