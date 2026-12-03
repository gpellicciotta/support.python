from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import subprocess
import sys
from threading import Thread

import pytest

import support_python
from support_python import player, recording

RECORDING_NAMES = ["ScenarioError", "ScenarioStep", "load_scenario", "validate_options", "record_scenario"]
PLAYER_NAMES = ["render_recording", "render_recording_file"]


@pytest.mark.parametrize(("module", "names"), [(recording, RECORDING_NAMES), (player, PLAYER_NAMES)])
def test_public_names_are_listed_and_re_exported(module, names):
    assert sorted(module.__all__) == sorted(names)
    for name in names:
        assert name in support_python.__all__
        assert getattr(support_python, name) is getattr(module, name)


@pytest.mark.parametrize("module", [recording, player])
def test_private_helpers_stay_out_of_every_all(module):
    private = [name for name in vars(module) if name.startswith("_") and not name.startswith("__")]
    assert private
    for name in private:
        assert name not in module.__all__
        assert name not in support_python.__all__


def test_importing_the_package_does_not_import_playwright():
    code = "import sys, support_python; print('playwright' in sys.modules)"
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert result.stdout.strip() == "False"


@pytest.mark.slow
def test_root_api_records_a_rest_scenario_and_renders_its_player(tmp_path):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"ready": True}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            action = {
                "rest": {"method": "GET", "url": f"http://127.0.0.1:{server.server_port}/status"},
                "expect": {"json": {"/ready": True}},
            }
            source = tmp_path / "scenario.md"
            source.write_text(
                f"# Check the service\n\n## Fetch the status\nRead it.\n```json\n{json.dumps(action)}\n```\n", encoding="utf-8"
            )
            target = tmp_path / "out.json"

            title, steps = support_python.load_scenario(source)
            assert (title, [step.kind for step in steps]) == ("Check the service", ["rest"])
            result = support_python.record_scenario(source, target)
        finally:
            server.shutdown()
            thread.join()

    assert result["passed"]
    assert json.loads(target.read_text(encoding="utf-8")) == result
    summary = support_python.render_recording_file(target, tmp_path / "out.html")
    assert summary["steps"] == 1
    assert summary["title"] == "Check the service"
    assert "Check the service" in (tmp_path / "out.html").read_text(encoding="utf-8")
