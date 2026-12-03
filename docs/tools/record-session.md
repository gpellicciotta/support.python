# Record Session

Scenario recorder and offline player exporter implemented in [record_session.py](../../src/support_python/tools/record_session.py) and exposed on the command line as `record-session`.
Specifications: [scenario and recording format](../specs/scenario-recording.md) and [JSON output](../specs/json-output.md).
Library use: [scenario recording tutorial](../tutorials/scenario-recording.md).

---

## Command-Line Interface
Run actions through the `record-session` console script, built on [recording.py](../../src/support_python/recording.py) and [player.py](../../src/support_python/player.py):
```bash
record-session record SCENARIO -o, --output RECORDING [--gap-threshold SECONDS] [--timeout SECONDS] [--dry-run] [--format text|json]
record-session render RECORDING [-o, --output HTML] [--format text|json]
```

Setup:
- Web steps need the `recording` extra and a Chromium build: `pip install support-python[recording]`, then `python -m playwright install chromium`.
- CLI steps need a POSIX host, because they run in a pseudo-terminal.
- REST steps need no extra setup.

`record` options:
- `SCENARIO` is a UTF-8 Markdown file in the [scenario format](../specs/scenario-recording.md#scenario).
- `record` validates the whole scenario first, then runs its steps in order and stops at the first failing step.
- `--output RECORDING` names the JSON recording. It must differ from `SCENARIO`, and its parent directory must exist.
- Each run replaces the recording atomically, including the steps up to a failure, and names its WebM video uniquely.
- `--gap-threshold SECONDS` caps each marked gap in the playback timeline (default: `2`).
- `--timeout SECONDS` sets the command timeout, HTTP socket timeout, and Playwright action timeout (default: `30`).
- `--dry-run` validates the scenario and reports the planned step kinds, without running steps or writing files.
- `--format text|json` selects a one-line summary or the JSON document on `stdout` (default: `text`).

`render` options:
- `RECORDING` is a JSON recording written by `record`.
- `--output HTML` names the player file (default: `RECORDING` with an `.html` extension). It must differ from `RECORDING`.
- The player is one self-contained HTML file that opens from disk without network access.
- A relative `video` file named by the recording is embedded as a base64 WebM data URI when it exists.
- See [Offline Player](../specs/scenario-recording.md#offline-player) for its panels and keyboard controls.

In `json` mode, log messages go to `stderr` so `stdout` holds only the JSON document.

Exit codes:
- `0` on success, and on a valid `--dry-run`.
- `1` when a step fails its expectation or cannot run, or on file I/O and JSON parsing failures.
- `2` on invalid arguments, invalid scenario syntax, or matching input and output paths.

---

## Examples
```bash
record-session record check-service.md --output out/check-service.json --dry-run
record-session record check-service.md --output out/check-service.json --timeout 60
record-session render out/check-service.json
record-session render out/check-service.json --output out/player.html --format json
```
