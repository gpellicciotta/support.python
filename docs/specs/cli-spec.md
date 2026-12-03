# Command-Line Interfaces

## Summary
| Command                 | State  | Route | Does                                                 |
| :---------------------- | :----- | :---- | :--------------------------------------------------- |
| `record-session record` | served | —     | Runs and records a Markdown scenario.                |
| `record-session render` | served | —     | Renders a JSON recording as an offline HTML player.  |

## Conventions
Use `help --verbose` for global options and `version` for the installed version.

## Scenario Recording
### Actions
#### Record a Scenario
```text
record-session record {{scenario-path}} -o, --output {{recording-path}} [--gap-threshold {{seconds}}] [--timeout {{seconds}}] [--dry-run] [--format text|json]
```

Runs each action in the [scenario format](scenario-recording.md) and writes a JSON recording through the first failing step.

**Notes**
- Install `support-python[recording]` and run `python -m playwright install chromium` to enable web actions.
- CLI actions require a POSIX host.
- `--gap-threshold` defaults to 2 seconds. It caps marked gaps in the playback timeline.
- `--timeout` defaults to 30 seconds. It sets the command timeout, HTTP socket timeout, and Playwright action timeout.
- `--output` uses an existing parent directory. Each run replaces the JSON atomically and names its video uniquely.
- `--dry-run` validates the scenario and reports the planned step kinds without executing or writing.
- `--format json` prints the recording or the dry-run plan. The default text format prints a summary.

**Errors**
- Exit code 1 indicates an execution, expectation, or file I/O failure.
- Exit code 2 indicates invalid arguments or scenario syntax.

**JSON Result**
```jsonc
{
  "steps": ["cli", "rest", "web"]
}
```

This example shows the dry-run plan. A live run returns the [recording document](scenario-recording.md#recording).

#### Render an Offline Player
```text
record-session render {{recording-path}} [-o, --output {{html-path}}] [--format text|json]
```

Renders a [recording document](scenario-recording.md#recording) into a self-contained HTML player that opens from disk.

**Notes**
- `--output` defaults to `{{recording-path}}` with a `.html` extension and must differ from the input path.
- Any relative `video` file referenced by the recording is embedded as a base64 WebM data URI when present.
- `--format json` prints the render summary (`recording`, `output`, `title`, `steps`, `video`).

**Errors**
- Exit code 1 indicates a file I/O or JSON parsing failure.
- Exit code 2 indicates invalid arguments or matching input and output paths.

**JSON Result**
```jsonc
{
  "recording": "out.json",
  "output": "out.html",
  "title": "Check the service",
  "steps": 3,
  "video": false
}
```
