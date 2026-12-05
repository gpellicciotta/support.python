## Walkthrough & Validation

### Summary
- All 19 examples in the JSON output spec are `jsonc` blocks with a two-space indent and one key per line.
- Optional keys carry `// optional`; always-present nullable keys, such as `branch` and `cwd`, do not.
- New examples cover `processes kill`, `agent-files list`, `agent-digest check`, and `lint-markdown check`, `fix`, and `rules`.
- New examples also cover `git-repository-backup list` and `backup`, and all four `config` commands.
- Example values come from the payload code and real `config` and `rules` output; paths and names are invented.
- No automated test applies: the change is documentation only.

### Verification
`python parse-examples.py docs/specs/json-output.md docs/specs/scenario-recording.md` strips `//` comments and parses every block (exit 0):

```text
docs/specs/json-output.md: 19 blocks, 19 jsonc
docs/specs/scenario-recording.md: 4 blocks, 1 jsonc
exit=0
```

`.venv/Scripts/lint-markdown check --offline docs/specs/json-output.md docs/specs/scenario-recording.md` (exit 0):

```text
All 2 markdown files passed linting.
```
