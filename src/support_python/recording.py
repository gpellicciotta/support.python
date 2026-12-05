"""Execute Markdown scenarios and record timed CLI, REST, and browser results."""

from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass
from datetime import datetime, timezone
import errno
from functools import partial
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import re
import shlex
from selectors import DefaultSelector, EVENT_READ
import socket
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import monotonic
from typing import Any, Optional
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

from .dates import format_datetime
from .files import atomic_write_text

__all__ = ["ScenarioError", "ScenarioStep", "load_scenario", "validate_options", "record_scenario"]

_WEB_ARGUMENTS = {
    "goto": {"url"},
    "click": {"selector"},
    "fill": {"selector", "value"},
    "press": {"selector", "key"},
    "text": {"selector"},
}
_EXPECTATIONS = {"cli": {"exit-code", "json"}, "rest": {"status", "json"}, "web": {"json"}}


class ScenarioError(ValueError):
    """Report invalid scenario syntax or options."""


@dataclass(frozen=True)
class ScenarioStep:
    """One validated action and its narration, expectations, and redactions."""

    title: str
    narration: str
    kind: str
    action: Any
    expect: dict[str, Any]
    redact: list[str]


def _strings(values: Any) -> bool:
    return isinstance(values, list) and all(isinstance(value, str) and value and "\0" not in value for value in values)


def _url(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        return parsed.scheme in {"http", "https"} and bool(parsed.hostname) and (parsed.port is None or parsed.port > 0)
    except ValueError:
        return False


def _decode(value: str) -> Any:
    def reject(constant: str) -> Any:
        raise ValueError(f"Invalid JSON constant {constant}")

    return json.loads(value, parse_constant=reject, parse_float=_finite_float)


def _finite_float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("JSON number exceeds floating point range")
    return result


def _parse_step(title: str, narration: str, data: Any) -> ScenarioStep:
    if not isinstance(data, dict):
        raise ScenarioError("expected an action object")
    kinds = _EXPECTATIONS.keys() & data.keys()
    if len(kinds) != 1 or data.keys() - (kinds | {"expect", "redact"}):
        raise ScenarioError("expected exactly one cli, rest, or web action")
    kind = kinds.pop()
    action = data[kind]
    if kind == "cli":
        if (
            not isinstance(action, list)
            or not action
            or not action[0]
            or not all(isinstance(arg, str) and "\0" not in arg for arg in action)
        ):
            raise ScenarioError("cli requires a nonempty argument array")
    else:
        if not isinstance(action, dict):
            raise ScenarioError(f"{kind} requires an object")
        if kind == "rest":
            headers = action.get("headers", {})
            if not isinstance(headers, dict) or not all(isinstance(value, str) for value in headers.values()):
                raise ScenarioError("REST headers must be a string map")
            required, optional = {"method", "url"}, {"headers", "json"}
        else:
            operation = action.get("action")
            if not isinstance(operation, str) or operation not in _WEB_ARGUMENTS:
                raise ScenarioError("unknown web action")
            required, optional = {"action"} | _WEB_ARGUMENTS[operation], set()
        if (
            required - action.keys()
            or action.keys() - (required | optional)
            or not all(isinstance(action[key], str) for key in required)
        ):
            raise ScenarioError(f"invalid {kind} action arguments")
        if "url" in action and not _url(action["url"]):
            raise ScenarioError("expected an HTTP or HTTPS URL")
    expect = data.get("expect", {})
    if isinstance(expect, dict) and "exit_code" in expect:
        raise ScenarioError("use 'exit-code' instead of 'exit_code'")
    if not isinstance(expect, dict) or expect.keys() - _EXPECTATIONS[kind]:
        raise ScenarioError(f"invalid expectations for {kind}")
    for key in expect.keys() & {"exit-code", "status"}:
        if type(expect[key]) is not int:
            raise ScenarioError(f"{key} must be an integer")
    fields = expect.get("json", {})
    if not isinstance(fields, dict) or any(
        (pointer and not pointer.startswith("/")) or re.search(r"~(?![01])", pointer) for pointer in fields
    ):
        raise ScenarioError("json expectations must map JSON Pointers to values")
    redact = data.get("redact", [])
    if not _strings(redact):
        raise ScenarioError("redact must be an array of nonempty strings")
    return ScenarioStep(title, narration, kind, action, expect, redact)


def load_scenario(source: Path) -> tuple[str, list[ScenarioStep]]:
    """Read and validate an entire UTF-8 scenario before any action runs."""
    lines = iter(line.strip() for line in Path(source).read_text(encoding="utf-8").splitlines() if line.strip())
    title = next(lines, "")
    if not title.startswith("# "):
        raise ScenarioError("expected a scenario title")
    steps = []
    for heading in lines:
        try:
            narration = next(lines, "")
            if not heading.startswith("## ") or not narration or narration.startswith(("#", "```")):
                raise ScenarioError("expected a step heading and one narration line")
            if next(lines, "") != "```json":
                raise ScenarioError("expected a json fence")
            payload = []
            for line in lines:
                if line == "```":
                    break
                payload.append(line)
            else:
                raise ScenarioError("unterminated json fence")
            steps.append(_parse_step(heading[3:], narration, _decode("\n".join(payload))))
        except ValueError as exc:
            reason = str(exc) if isinstance(exc, ScenarioError) else "invalid JSON action"
            raise ScenarioError(f"step {len(steps) + 1}: {reason}") from exc
    if not steps:
        raise ScenarioError("expected at least one step")
    return title[2:], steps


def _read_terminal(master: int, finished: Event, chunks: list[bytes], events: list[float], errors: list[OSError]) -> None:
    try:
        with DefaultSelector() as selector:
            selector.register(master, EVENT_READ)
            deadline = None
            while True:
                if finished.is_set() and deadline is None:
                    deadline = monotonic() + 0.1
                if deadline is not None and monotonic() >= deadline:
                    return
                if not selector.select(0.05):
                    if deadline is not None:
                        return
                    continue
                chunk = os.read(master, 65536)
                if not chunk:
                    return
                chunks.append(chunk)
                events.append(monotonic())
    except OSError as exc:
        if exc.errno != errno.EIO:  # Linux signals PTY EOF with EIO.
            errors.append(exc)


def _run_cli(argv: list[str], cwd: Path, timeout: float, events: list[float]) -> dict[str, Any]:
    if os.name != "posix":
        raise OSError("CLI recording requires a POSIX pseudo-terminal")
    master, slave = os.openpty()
    chunks: list[bytes] = []
    errors: list[OSError] = []
    finished = Event()
    reader = Thread(target=_read_terminal, args=(master, finished, chunks, events, errors))
    result: dict[str, Any] = {}
    try:
        reader.start()
        try:
            proc = subprocess.run(argv, cwd=cwd, stdin=slave, stdout=slave, stderr=slave, timeout=timeout, check=False)
            result["exit-code"] = proc.returncode
        except subprocess.TimeoutExpired:
            result["error"] = "command timed out"
        finally:
            os.close(slave)
            finished.set()
            reader.join()
    finally:
        os.close(master)
    if errors:
        raise errors[0]
    result["output"] = b"".join(chunks).decode("utf-8", errors="replace").replace("\r\n", "\n")
    return result


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        """Return redirects to the recorder as HTTP responses."""
        return None


def _run_rest(action: dict[str, Any], timeout: float) -> dict[str, Any]:
    headers = action.get("headers", {}).copy()
    body = None
    if "json" in action:
        body = json.dumps(action["json"]).encode("utf-8")
        if not any(key.lower() == "content-type" for key in headers):
            headers["Content-Type"] = "application/json"
    request = Request(action["url"], data=body, headers=headers, method=action["method"])
    try:
        response = build_opener(_NoRedirect()).open(request, timeout=timeout)
    except HTTPError as exc:
        response = exc
    with response:
        return {
            "status": response.code,
            "headers": [[key, value] for key, value in response.headers.items()],
            "output": response.read().decode("utf-8", errors="replace"),
        }


def _run_web(page: Any, action: dict[str, str]) -> dict[str, Any]:
    name = action["action"]
    if name == "goto":
        response = page.goto(action["url"])
        if response is not None and not response.ok:
            return {"output": "", "error": f"page navigation returned HTTP {response.status}"}
        return {"output": ""}
    locator = page.locator(action["selector"])
    if name == "text":
        return {"output": locator.inner_text()}
    if name == "fill":
        locator.fill(action["value"])
    elif name == "press":
        locator.press(action["key"])
    else:
        locator.click()
    return {"output": ""}


def _pointer(value: Any, path: str) -> Any:
    for segment in path.split("/")[1:]:
        key = segment.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict):
            value = value[key]
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", key):
            value = value[int(key)]
        else:
            raise KeyError(key)
    return value


def _json_equal(actual: Any, expected: Any) -> bool:
    if isinstance(actual, bool) or isinstance(expected, bool):
        return type(actual) is type(expected) and actual == expected
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(_json_equal(a, b) for a, b in zip(actual, expected))
    if isinstance(actual, dict) and isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(_json_equal(actual[key], value) for key, value in expected.items())
    return actual == expected


def _expectation_error(step: ScenarioStep, result: dict[str, Any]) -> Optional[str]:
    if step.kind == "cli" and result["exit-code"] != step.expect.get("exit-code", 0):
        return "unexpected exit code"
    if step.kind == "rest":
        status = result["status"]
        if status != step.expect.get("status", status) or ("status" not in step.expect and not 200 <= status < 300):
            return "unexpected HTTP status"
    fields = step.expect.get("json", {})
    if fields:
        try:
            output = _decode(result["output"])
            if not all(_json_equal(_pointer(output, path), expected) for path, expected in fields.items()):
                return "JSON value did not match"
        except ValueError:
            return "output is not usable JSON"
        except (KeyError, IndexError):
            return "expected JSON field is missing"
    return None


_REDACTED = "[redacted]"
_SECRET_KEY = r"(?:[\w-]*(?:password|passwd|secret|token|api[-_]?key)[\w-]*|authorization|proxy-authorization|set-cookie|cookie)"
_COOKIE_HEADER = re.compile(r"(?im)\b((?:set-cookie|cookie|(?:proxy-)?authorization)\s*:\s*)[^\r\n]+")
_CREDENTIAL_ARGUMENT = re.compile(rf"""(?ix)(--{_SECRET_KEY}\s+|\bbearer\s+)(?:"[^"]*"|'[^']*'|[^\s,;"']+)""")
_CREDENTIAL = re.compile(rf"""(?ix)(?<![\w-])({_SECRET_KEY}["']?\s*[:=]\s*)("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[^\s,;}}&]+)""")
_URL_HOST = re.compile(r"(?i)(https?://)[^/\s\"'<>?#]+")
# Machine paths start at a drive, a UNC share, or a root that holds user or machine data; route paths such as
# `/api/...` and relative file names stay readable.
_MACHINE_ROOT = r"(?:[A-Za-z]:[\\/]|\\\\|/(?:home|Users|root|tmp|var|mnt|media|opt|srv|private|run|Volumes|data)(?=[\\/]))"
_QUOTED_PATH = re.compile(rf"""(["'])({_MACHINE_ROOT}(?:(?!\1)[^\r\n])*)(\1)""")
_PATH = re.compile(rf"""(?<![^\s"'=(\[])({_MACHINE_ROOT}[^\s"'<>;,()\[\]{{}}]*)""")


def _machine_names() -> list[str]:
    names = {socket.gethostname(), socket.getfqdn()}
    names |= {name.split(".", 1)[0] for name in names}
    return sorted((name for name in names if name and name != "localhost"), key=len, reverse=True)


# Hosts are redacted by name only when they are this machine, localhost, or an IPv4 address: a generic dotted-name
# rule also hid file names, Java packages and data set names.
_HOST = re.compile(
    r"(?i)(?<![\w@.])(?:localhost|(?:\d{1,3}\.){3}\d{1,3}"
    + "".join("|" + re.escape(name) for name in _machine_names())
    + r")(?![\w-])"
)
_TERMINAL_ESCAPE = re.compile(r"\x1b(?:\][^\x07\x1b]*(?:\x07|\x1b\\)|\[[0-?]*[ -/]*[@-~])")


def _redact_text(value: str, literals: Optional[re.Pattern[str]]) -> str:
    value = _TERMINAL_ESCAPE.sub("", value)
    if literals:
        value = literals.sub(_REDACTED, value)
    value = _COOKIE_HEADER.sub(r"\g<1>[redacted]", value)

    def redact_credential(match: re.Match[str]) -> str:
        # Bare numbers are counts or limits, such as `"tokens": 19836`, never credentials.
        if re.fullmatch(r"-?\d+(?:\.\d+)?", match[2]):
            return match[0]
        quote = match[2][0] if match[2][0] in "\"'" else ""
        return f"{match[1]}{quote}{_REDACTED}{quote}"

    value = _CREDENTIAL.sub(redact_credential, value)
    value = _CREDENTIAL_ARGUMENT.sub(r"\g<1>[redacted]", value)
    value = _URL_HOST.sub(r"\g<1>[redacted]", value)
    value = _QUOTED_PATH.sub(r"\g<1>[redacted]\g<3>", value)
    value = _PATH.sub(_REDACTED, value)
    value = _HOST.sub(_REDACTED, value)
    return value


def _redact_json(value: Any, literals: Optional[re.Pattern[str]]) -> Any:
    """Return a JSON value with secret-key values replaced and the text rules applied to other strings."""
    if isinstance(value, dict):
        return {
            _redact_text(key, literals): (
                _REDACTED
                if isinstance(item, (str, list, dict)) and re.fullmatch(_SECRET_KEY, key, re.IGNORECASE)
                else _redact_json(item, literals)
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact_json(item, literals) for item in value]
    if isinstance(value, str):
        return _redact_text(value, literals)
    return value


def _redact_body(value: str, literals: Optional[re.Pattern[str]]) -> str:
    """Redact a JSON object or array structurally, so it stays valid JSON; redact any other text with the text rules."""
    text = _TERMINAL_ESCAPE.sub("", value)
    body = text.strip()
    if body[:1] not in ("{", "["):
        return _redact_text(value, literals)
    try:
        data = json.loads(body)
    except ValueError:
        return _redact_text(value, literals)
    newline = next((ending for ending in ("\r\n", "\n", "\r") if ending in body), None)
    serialized = json.dumps(_redact_json(data, literals), indent=2 if newline else None, ensure_ascii=False)
    if newline and newline != "\n":
        serialized = serialized.replace("\n", newline)
    start = text.index(body)
    return text[:start] + serialized + text[start + len(body) :]


def _literal_pattern(steps: list[ScenarioStep]) -> Optional[re.Pattern[str]]:
    literals = {value for step in steps for value in step.redact}
    for step in steps:
        if step.kind == "rest":
            for key, value in step.action.get("headers", {}).items():
                if value and re.fullmatch(_SECRET_KEY, key, flags=re.IGNORECASE):
                    literals.add(value)
                    if key.lower().endswith("authorization") and " " in value:
                        literals.add(value.split(" ", 1)[1])
        if step.kind != "cli" and "url" in step.action:
            url = urlsplit(step.action["url"])
            literals.update(value for value in (url.hostname, url.username, url.password) if value)
    hostname = socket.gethostname()
    if hostname:
        literals.add(hostname)
    choices = sorted(literals, key=lambda value: (-len(value), value))
    return re.compile("|".join(map(re.escape, choices))) if choices else None


_VIDEO_REDACTION = """
function installRedaction(rules, secretKey) {
    const patterns = rules.map(([source, flags]) => new RegExp(source, flags));
    const secretField = new RegExp('^' + secretKey + '$', 'i');
    const masked = new Map();
    const ignored = new Set(['HEAD', 'SCRIPT', 'STYLE', 'TEMPLATE', 'NOSCRIPT']);

    function matches(text) {
        return patterns.some(pattern => {
            pattern.lastIndex = 0;
            return pattern.test(text);
        });
    }

    function scan(root, hide) {
        const parts = [];
        let length = 0;
        function walk(node) {
            if (node.nodeType === Node.TEXT_NODE && node.length) {
                parts.push({text: node.data, node, end: length + node.length});
                length += node.length;
            }
            else if (node.nodeType === Node.ELEMENT_NODE && !ignored.has(node.tagName)) {
                const isInput = node instanceof HTMLInputElement;
                const isTextarea = node instanceof HTMLTextAreaElement;
                if ((isInput && node.type === 'password') ||
                    ((isInput || isTextarea) &&
                     (secretField.test(node.name) || secretField.test(node.id) || matches(node.value || node.placeholder)))) {
                    hide.add(node);
                }
                if (node instanceof HTMLElement && matches(node.title)) {
                    hide.add(node);
                }
                if (node.shadowRoot) {
                    scan(node.shadowRoot, hide);
                }
                node.childNodes.forEach(walk);
            }
        }
        root.childNodes.forEach(walk);
        const text = parts.map(part => part.text).join('');
        for (const pattern of patterns) {
            let first = 0;
            let last = 0;
            for (const match of text.matchAll(pattern)) {
                while (parts[first].end <= match.index) {
                    first++;
                }
                last = Math.max(last, first);
                while (parts[last].end < match.index + match[0].length) {
                    last++;
                }
                let element = parts[first].node.parentElement;
                while (element && !element.contains(parts[last].node)) {
                    element = element.parentElement;
                }
                element = element || root.host || document.documentElement;
                hide.add(element.closest('select') || element);
            }
        }
    }

    function refreshMasks() {
        const hide = new Set();
        scan(document, hide);
        for (const element of [...hide]) {
            let painted = element;
            while (painted !== document.documentElement && getComputedStyle(painted).display === 'contents') {
                painted = painted.parentElement || painted.getRootNode().host || document.documentElement;
            }
            if (painted !== element) {
                hide.delete(element);
                hide.add(painted);
            }
        }
        for (const [element, [value, priority]] of masked) {
            if (!hide.has(element)) {
                element.style.setProperty('opacity', value, priority);
                masked.delete(element);
            }
        }
        for (const element of hide) {
            const value = element.style.getPropertyValue('opacity');
            const priority = element.style.getPropertyPriority('opacity');
            if (value !== '0' || priority !== 'important') {
                masked.set(element, [value, priority]);
                element.style.setProperty('opacity', '0', 'important');
            }
        }
    }

    function refresh() {
        try {
            refreshMasks();
        }
        catch {
            const style = document.documentElement?.style;
            if (style && (style.getPropertyValue('opacity') !== '0' || style.getPropertyPriority('opacity') !== 'important')) {
                style.setProperty('opacity', '0', 'important');
            }
        }
    }

    new MutationObserver(refresh).observe(document, {
        subtree: true, childList: true, characterData: true, attributes: true
    });
    function beforeFrame() {
        refresh();
        requestAnimationFrame(beforeFrame);
    }
    requestAnimationFrame(beforeFrame);
}
"""


def _video_redaction_script(literals: Optional[re.Pattern[str]]) -> str:
    patterns = (_COOKIE_HEADER, _CREDENTIAL, _CREDENTIAL_ARGUMENT, _URL_HOST, _QUOTED_PATH, _PATH, _HOST)
    if literals:
        patterns = (literals, *patterns)
    rules = [
        (
            re.sub(r"^\(\?[imx]+\)", "", pattern.pattern),
            "g" + ("i" if pattern.flags & re.I else "") + ("m" if pattern.flags & re.M else ""),
        )
        for pattern in patterns
    ]
    return f"({_VIDEO_REDACTION})({json.dumps(rules)}, {json.dumps(_SECRET_KEY)})"


def _playback(events: list[float], start: float, threshold: float, steps: list[dict[str, Any]]) -> list[dict[str, float]]:
    gaps = []
    removed = 0.0
    for previous, current in zip(events, events[1:]):
        duration = current - previous
        if duration > threshold:
            offset = previous - start
            gaps.append(
                {"offset": offset, "duration": duration, "playback-offset": offset - removed, "playback-duration": threshold}
            )
            removed += duration - threshold
    gap_index = 0
    removed = 0.0
    for step in steps:
        while gap_index < len(gaps) and gaps[gap_index]["offset"] < step["offset"]:
            removed += gaps[gap_index]["duration"] - threshold
            gap_index += 1
        step["playback-offset"] = step["offset"] - removed
    return gaps


def _timestamp() -> str:
    return format_datetime(datetime.now(timezone.utc))


def validate_options(source: Path, target: Path, gap_threshold: float, timeout: float) -> None:
    """Validate path separation and positive finite timing options."""
    if Path(source).resolve() == Path(target).resolve():
        raise ScenarioError("the recording path must differ from the scenario path")
    if not math.isfinite(gap_threshold) or gap_threshold <= 0 or not math.isfinite(timeout) or timeout <= 0:
        raise ScenarioError("gap threshold and timeout must be positive finite seconds")
    if not Path(target).parent.is_dir():
        raise FileNotFoundError("the recording parent directory must exist")
    if Path(target).is_dir():
        raise IsADirectoryError("the recording path must be a file")


def _open_browser(stack: ExitStack, contexts: ExitStack, directory: Path, timeout: float, script: str) -> tuple[Any, Any, Any]:
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError as exc:
        raise RuntimeError("install the recording extra and Chromium for web steps") from exc

    try:
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch(timeout=timeout * 1000)
        stack.callback(browser.close)
        context = browser.new_context(record_video_dir=directory)
        contexts.callback(context.close)
        context.add_init_script(script)
        context.set_default_timeout(timeout * 1000)
        page = context.new_page()
        return page, page.video, Error
    except Error as exc:
        raise RuntimeError("Chromium recording could not start") from exc


def record_scenario(source: Path, target: Path, *, gap_threshold: float = 2.0, timeout: float = 30.0) -> dict[str, Any]:
    """Run a scenario and atomically write its redacted JSON, including failed steps."""
    source, target = Path(source), Path(target)
    validate_options(source, target, gap_threshold, timeout)
    title, steps = load_scenario(source)
    literals = _literal_pattern(steps)
    redact = partial(_redact_text, literals=literals)
    redact_body = partial(_redact_body, literals=literals)
    recorded: list[dict[str, Any]] = []
    start_time = _timestamp()
    start = monotonic()
    events = [start]
    page = video = None
    video_start = None
    runtime_errors = (OSError, ValueError, RuntimeError, subprocess.SubprocessError, HTTPException)
    video_target = None
    with ExitStack() as staging:
        video_path = None
        with ExitStack() as browsers, ExitStack() as contexts:
            for step in steps:
                step_start = monotonic()
                events.append(step_start)
                entry = {
                    "title": redact(step.title),
                    "narration": redact(step.narration),
                    "kind": step.kind,
                    "start-time": _timestamp(),
                    "offset": step_start - start,
                    "output": "",
                }
                if step.kind == "cli":
                    entry["command"] = redact(shlex.join(step.action))
                elif step.kind == "rest":
                    entry.update(method=step.action["method"], url=redact(step.action["url"]))
                    if "json" in step.action:
                        entry["request-body"] = redact_body(json.dumps(step.action["json"], indent=2))
                try:
                    if step.kind == "cli":
                        result = _run_cli(step.action, source.resolve().parent, timeout, events)
                    elif step.kind == "rest":
                        result = _run_rest(step.action, timeout)
                    else:
                        if page is None:
                            directory = Path(staging.enter_context(TemporaryDirectory(dir=target.parent)))
                            page, video, browser_error = _open_browser(
                                browsers, contexts, directory, timeout, _video_redaction_script(literals)
                            )
                            runtime_errors += (browser_error,)
                            video_start = monotonic()
                        entry["video-offset"] = max(0.0, step_start - video_start)
                        result = _run_web(page, step.action)
                    error = result.get("error") or _expectation_error(step, result)
                    entry.update(result)
                except runtime_errors as exc:
                    error = str(exc) if isinstance(exc, RuntimeError) else f"{type(exc).__name__} while running {step.kind}"
                entry["output"] = redact_body(entry["output"])
                if "headers" in entry:
                    entry["headers"] = [
                        [redact(key), _REDACTED if re.fullmatch(_SECRET_KEY, key, re.IGNORECASE) else redact_body(value)]
                        for key, value in entry["headers"]
                    ]
                if error:
                    entry["error"] = redact(error)
                end = monotonic()
                events.append(end)
                entry.update(duration=end - step_start, passed=not error)
                recorded.append(entry)
                if error:
                    break
            contexts.close()
            if video is not None:
                video_path = Path(video.path())
        recording = {
            "version": 2,
            "title": redact(title),
            "start-time": start_time,
            "passed": recorded[-1]["passed"],
            "duration": events[-1] - start,
            "steps": recorded,
            "gaps": _playback(events, start, gap_threshold, recorded),
        }
        if video_path is not None:
            video_target = target.parent / f"recording-{uuid4().hex}.webm"
            video_path.chmod(0o600)
            video_path.replace(video_target)
            recording["video"] = video_target.name
        try:
            atomic_write_text(target, json.dumps(recording, indent=2) + "\n", newline="\n")
        except BaseException:
            if video_target is not None:
                video_target.unlink(missing_ok=True)
            raise
    return recording
