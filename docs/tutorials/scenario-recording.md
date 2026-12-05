# Scenario Recording

These modules run Markdown scenarios, record their results, and export offline players:
- [recording.py](../../src/support_python/recording.py): scenario parsing and validation (`load_scenario`, `validate_options`) and recording (`record_scenario`).
- [player.py](../../src/support_python/player.py): self-contained HTML players (`render_recording`, `render_recording_file`).

The [record-session](../tools/record-session.md) tool wraps the same functions.
See the [scenario and recording format](../specs/scenario-recording.md) for the step actions, expectations, and JSON fields.

## Validate a Scenario
`load_scenario` reads and validates a whole scenario before any step runs.
It returns the title and a list of frozen `ScenarioStep` objects, and raises `ScenarioError` on invalid syntax:

```python
from pathlib import Path
from support_python import ScenarioError, load_scenario, validate_options

source = Path("scenarios/check-service.md")
target = Path("out/check-service.json")
try:
    validate_options(source, target, gap_threshold=2.0, timeout=30.0)
    title, steps = load_scenario(source)
except ScenarioError as exc:
    raise SystemExit(f"Invalid scenario: {exc}")
print(title, [step.kind for step in steps])  # Check the service ['cli', 'rest', 'web']
```

`validate_options` raises `ScenarioError` when the recording path equals the scenario or a timing is not positive.
A missing parent directory raises `FileNotFoundError`, and a directory as recording path raises `IsADirectoryError`.
Each `ScenarioStep` holds `title`, `narration`, `kind`, `action`, `expect`, and `redact`.

## Record a Scenario
`record_scenario` validates the options and scenario, runs each step, and writes the redacted JSON recording atomically:

```python
from support_python import record_scenario

recording = record_scenario(source, target, gap_threshold=2.0, timeout=30.0)
if not recording["passed"]:
    failed = next(step for step in recording["steps"] if not step["passed"])
    print(f"{failed['title']}: {failed.get('error', 'expectation failed')}")
```

- It returns the same document it writes, so callers need not read the file back.
- A failing step stops the run, but the recording still covers every step up to and including that failure.
- CLI steps need a POSIX host, and web steps need the `recording` extra with a Chromium build.
- Importing `support_python` never imports Playwright; `record_scenario` loads it only for scenarios with web steps.
- Pass literals through each step's `redact` list; they are removed from the whole recording, earlier steps included.

## Render an Offline Player
`render_recording_file` turns a recording file into one HTML file that opens from disk without network access:

```python
from support_python import render_recording_file

summary = render_recording_file(target, target.with_suffix(".html"))
print(summary["steps"], summary["video"])
```

- It embeds the recording's relative `video` file as a base64 WebM data URI when that file exists.
- It raises `ValueError` when the output path equals the recording path or the document has no `steps` list.
- The summary holds `recording`, `output`, `title`, `steps`, and `video`, as `record-session render --format json` prints it.
- The player renders version 2 recordings and older version 1 recordings alike.

`render_recording` returns the HTML for a recording dictionary that is already in memory:

```python
from support_python import render_recording

html = render_recording(recording)
```

Pass `video_path` to embed a WebM file from another location.
