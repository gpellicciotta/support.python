## Walkthrough & Validation

### Summary
- Added `docs/tools/record-session.md` in the shape of the other tool references.
- Added `record-session` `record` and `render` documents to `docs/specs/json-output.md`; it now counts six tools.
- Deleted `docs/specs/cli-spec.md`; `docs/index.md` and `README.md` link the new page.

### Markdown lint
`python -m support_python.tools.lint_markdown check --offline docs README.md CHANGELOG.md` (exit 0):

```text
All 34 markdown files passed linting.
```

The full-repository run reports the same 7 `MD014` issues before and after this change, all in the frozen `tests/fixtures/agent_digest/` snapshot.

### Documented behavior
Scenario from the example in `docs/specs/scenario-recording.md`; `R="python -m support_python.tools.record_session"`.

```text
$ $R record check-service.md --output out.json --dry-run --format json
{
  "steps": [
    "cli",
    "rest",
    "web"
  ]
}
exit=0
$ $R record check-service.md --output out.json --dry-run
Validated 3 steps. No actions ran.
exit=0
$ $R render r.json --format json
{
  "recording": "...\rs\r.json",
  "output": "...\rs\r.html",
  "title": "T",
  "steps": 0,
  "video": false
}
exit=0
$ $R render r.json -o r.json
**[ERROR]** the output path must differ from the recording path
exit=2
$ $R record check-service.md --output check-service.md
**[ERROR]** the recording path must differ from the scenario path
exit=2
```

### Review round 1 rework
Fixed the `--output` constraint wording, listed `record-session` among tools without `config`, and used `array[string]`.

`python -m support_python.tools.lint_markdown check --offline docs README.md CHANGELOG.md` (exit 0):

```text
All 34 markdown files passed linting.
```
