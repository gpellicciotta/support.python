# Command-Line Interfaces

## Summary
| Command                 | State  | Route | Does                                  |
| :---------------------- | :----- | :---- | :------------------------------------ |
| `record-session record` | served | —     | Runs and records a Markdown scenario. |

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
