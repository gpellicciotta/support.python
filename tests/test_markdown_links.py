"""Tests for how rule MD018 classifies external link failures as errors or warnings."""

from __future__ import annotations

from contextlib import contextmanager
import email.utils
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import socket
import ssl
import subprocess
import sys
import threading
import time
from typing import Iterator, List, Optional, Tuple
import urllib.error
from unittest.mock import patch

import pytest

from support_python.markdown.lint import LintIssue, MarkdownLinter
from support_python.markdown.profiles import load_profile

SRC_DIR = Path(__file__).resolve().parents[1] / "src"


class _Handler(BaseHTTPRequestHandler):
    """Answer ``/{status}`` with that status; ``/retry/{seconds}`` answers 429 once, then 200."""

    hits: List[Tuple[str, str]] = []

    def _answer(self) -> None:
        _Handler.hits.append((self.command, self.path))
        parts = self.path.strip("/").split("/")
        headers = {}
        if parts[0] == "retry":
            status = 429 if _Handler.hits.count((self.command, self.path)) == 1 else 200
            headers["Retry-After"] = parts[1]
        elif parts[0] == "always-429":
            status = 429
            headers["Retry-After"] = "0"
        else:
            status = int(parts[0])
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_GET = do_HEAD = _answer

    def log_message(self, format: str, *args: object) -> None:
        pass


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    _Handler.hits = []
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}"
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join()


def _lint(url: str, linter: Optional[MarkdownLinter] = None, **options: object) -> List[LintIssue]:
    linter = linter or MarkdownLinter(enabled_rules={"MD018"}, **options)  # type: ignore[arg-type]
    return linter.lint_content(Path("test.md"), f"# Links\n\nSee [link]({url}).\n".encode())


def _severities(url: str, **options: object) -> List[str]:
    return [issue.severity for issue in _lint(url, **options)]


@pytest.mark.parametrize(
    "status, expected",
    [(401, "WARNING"), (403, "WARNING"), (429, "WARNING"), (500, "WARNING"), (503, "WARNING"), (400, "ERROR"), (404, "ERROR")]
    + [(410, "ERROR"), (451, "ERROR")],
)
def test_default_severity_per_status(server: str, status: int, expected: str) -> None:
    issues = _lint(f"{server}/{status}")
    assert [issue.severity for issue in issues] == [expected]
    assert issues[0].line_number == 3
    assert issues[0].message.endswith(f"failed validation: HTTP {status}")


@pytest.mark.parametrize(
    "status, expected",
    [(403, "ERROR"), (429, "ERROR"), (503, "ERROR"), (404, "WARNING"), (410, "WARNING"), (401, "WARNING")],
)
def test_option_names_the_error_statuses(server: str, status: int, expected: str) -> None:
    assert _severities(f"{server}/{status}", link_error_statuses="403, 429,500-599") == [expected]


def test_reachable_link_has_no_issue(server: str) -> None:
    assert _severities(f"{server}/200", link_error_statuses="400-599,network") == []


@pytest.mark.parametrize(
    "failure",
    [
        urllib.error.URLError(socket.gaierror(-2, "Name or service not known")),
        urllib.error.URLError(socket.timeout("timed out")),
        socket.timeout("timed out"),
        urllib.error.URLError(ConnectionRefusedError(111, "Connection refused")),
        ConnectionResetError(104, "Connection reset by peer"),
    ],
    ids=["dns", "connect-timeout", "read-timeout", "refused", "reset"],
)
def test_network_failures_are_warnings_unless_named(failure: Exception) -> None:
    with patch("urllib.request.urlopen", side_effect=failure):
        assert _severities("https://unreachable-host.org/page") == ["WARNING"]
        assert _severities("https://unreachable-host.org/page", link_error_statuses="404") == ["WARNING"]
        assert _severities("https://unreachable-host.org/page", link_error_statuses="404,network") == ["ERROR"]


def test_certificate_failure_stays_an_error() -> None:
    failure = urllib.error.URLError(ssl.SSLCertVerificationError("certificate verify failed"))
    with patch("urllib.request.urlopen", side_effect=failure):
        assert _severities("https://bad-certificate.org/page") == ["ERROR"]


@pytest.mark.parametrize("value", ["abc", "200", "599-500", "403-", "1000"])
def test_invalid_status_list_is_rejected(value: str) -> None:
    with pytest.raises(ValueError, match="link error status"):
        MarkdownLinter(link_error_statuses=value)


def test_warning_is_cached_as_warning(server: str) -> None:
    linter = MarkdownLinter(enabled_rules={"MD018"})
    first = _lint(f"{server}/403", linter)
    hits = len(_Handler.hits)
    second = _lint(f"{server}/403", linter)
    assert [issue.severity for issue in first + second] == ["WARNING", "WARNING"]
    assert len(_Handler.hits) == hits


def test_429_is_retried_once_after_retry_after(server: str) -> None:
    assert _severities(f"{server}/retry/0") == []
    assert _Handler.hits == [("HEAD", "/retry/0")] * 2


def test_429_is_retried_only_once(server: str) -> None:
    assert _severities(f"{server}/always-429") == ["WARNING"]
    assert _Handler.hits == [("HEAD", "/always-429")] * 2


def test_429_is_not_retried_when_retry_after_exceeds_timeout(server: str) -> None:
    assert _severities(f"{server}/retry/60", timeout=5.0) == ["WARNING"]
    assert _Handler.hits == [("HEAD", "/retry/60")]


def test_429_retry_waits_until_an_http_date() -> None:
    date = email.utils.formatdate(time.time() + 3, usegmt=True)
    failure = urllib.error.HTTPError("https://busy.org", 429, "Too Many Requests", {"Retry-After": date}, None)  # type: ignore[arg-type]
    with patch("urllib.request.urlopen", side_effect=failure) as mock_open, patch("time.sleep") as sleep:
        assert _severities("https://busy.org/page", timeout=10.0) == ["WARNING"]
    assert mock_open.call_count == 2
    assert 0 < sleep.call_args[0][0] <= 3


def test_config_file_sets_error_statuses(tmp_path: Path) -> None:
    config = tmp_path / ".lint-markdown.json"
    config.write_text(json.dumps({"link_error_statuses": ["403", "network"]}), encoding="utf-8")
    profile = load_profile(config)
    assert profile.link_error_statuses == ("403", "network")


@contextmanager
def _sample(tmp_path: Path, server: str) -> Iterator[Path]:
    (tmp_path / "sample.md").write_text(f"# Links\n\nSee [a]({server}/403) and [b]({server}/503).\n", encoding="utf-8")
    yield tmp_path


def _run_cli(cwd: Path, *args: str, env: Optional[dict[str, str]] = None) -> subprocess.CompletedProcess[str]:
    environ = {key: value for key, value in os.environ.items() if not key.startswith("LINT_MARKDOWN_")}
    environ.update({"PYTHONPATH": str(SRC_DIR), "HOME": str(cwd), "XDG_CONFIG_HOME": str(cwd / "xdg"), **(env or {})})
    command = [sys.executable, "-m", "support_python.tools.lint_markdown", *args]
    return subprocess.run(command, cwd=cwd, env=environ, capture_output=True, text=True, timeout=60)


def test_cli_reports_warnings_without_failing(tmp_path: Path, server: str) -> None:
    with _sample(tmp_path, server) as cwd:
        text = _run_cli(cwd, "check", "sample.md")
        assert text.returncode == 0, text.stderr
        assert f"sample.md:3:9: warning: MD018 [valid-external-links] External link '{server}/403'" in text.stdout
        assert "2 warnings" in text.stdout + text.stderr

        report = _run_cli(cwd, "check", "--format", "json", "sample.md")
        assert report.returncode == 0, report.stderr
        payload = json.loads(report.stdout)
        assert payload["issues"] == []
        assert [(w["path"], w["line"]) for w in payload["warnings"]] == [("sample.md", 3)] * 2

        fixed = _run_cli(cwd, "fix", "--format", "json", "sample.md")
        assert fixed.returncode == 0, fixed.stderr
        assert len(json.loads(fixed.stdout)["warnings"]) == 2


def test_cli_fails_on_named_statuses(tmp_path: Path, server: str) -> None:
    with _sample(tmp_path, server) as cwd:
        result = _run_cli(cwd, "check", "--link-error-statuses", "403", "sample.md")
        assert result.returncode == 1, result.stderr
        assert "Found 1 lint issue and 1 warning across 1 file" in result.stdout + result.stderr

        from_env = _run_cli(cwd, "check", "sample.md", env={"LINT_MARKDOWN_LINK_ERROR_STATUSES": "500-599"})
        assert from_env.returncode == 1, from_env.stderr

        (cwd / ".lint-markdown.json").write_text('{"link-error-statuses": ["403"]}', encoding="utf-8")
        assert _run_cli(cwd, "check", "sample.md").returncode == 1
        assert _run_cli(cwd, "check", "--link-error-statuses", "404", "sample.md").returncode == 0
        assert _run_cli(cwd, "check", "--offline", "sample.md").returncode == 0


def test_cli_rejects_invalid_status_list(tmp_path: Path) -> None:
    (tmp_path / "sample.md").write_text("# Title\n", encoding="utf-8")
    result = _run_cli(tmp_path, "check", "--link-error-statuses", "often", "sample.md")
    assert result.returncode == 2
    assert "link error status" in result.stderr
