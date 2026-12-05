# Migrating to support-python v4.0.0

Map every breaking change since v3.0.0 to its v4.0.0 replacement.
Version 4.0.0 makes every JSON document follow the [JSON Guidelines](https://github.com/gpellicciotta/dev-guidelines/blob/main/guidelines/json-guidelines.md): kebab-case keys and UTC `Z` times.
Python attribute and parameter names are unchanged; only the JSON forms change.
The `**[breaking]**` entries in the [CHANGELOG](../CHANGELOG.md) list each change.
Upgrading from v2.x? Read [migration-v3.md](migration-v3.md) first.

---

## JSON Output
| Tool             | Document             | v3.x                                 | v4.0.0                                            |
| :--------------- | :------------------- | :----------------------------------- | :------------------------------------------------ |
| `processes`      | `list --format json` | `started`, local time without a zone | `start-time`, UTC with a `Z` suffix               |
| `lint-markdown`  | `check` and `fix`    | `files_checked`, `dry_run`           | `files-checked`, `dry-run`                        |
| `lint-markdown`  | Issue objects        | `rule_id`, `rule_name`               | `rule-id`, `rule-name`                            |
| `lint-markdown`  | `rules`              | `scope` values such as `code_fence`  | `code-fence`; plugins keep `code_fence` in Python |
| `agent-digest`   | `generate`           | `dry_run`                            | `dry-run`                                         |
| `agent-digest`   | `generate`, `check`  | `digest.max_bytes`                   | `digest.max-bytes`                                |
| `agent-files`    | `list`               | `instructions_file`, `skills_dir`    | `instructions-file`, `skills-dir`                 |
| `agent-files`    | `list`               | `not found`, `unknown`, `n/a` values | `executable`, `version`, `skills-dir` omitted     |
| `record-session` | `record`             | Recording version `1`                | Recording version `2`; see [Files](#files)        |

---

## Library API
`json_serial`, and therefore `render_output(..., output_format="json")`, changed its output:
- Dataclass fields become kebab-case keys, such as `start_time` as `start-time`; nested dataclasses too.
- Datetimes become UTC `YYYY-MM-DDTHH:MM:SSZ` strings at second precision; naive values count as local time.
- Dates become `YYYY-MM-DD`; objects with `to_wire` keep their own keys.

`CliLogger.emit_json` indents by two spaces by default; pass `indent=None` for the old compact line.

`LintIssue.to_dict` returns `rule-id` and `rule-name` instead of `rule_id` and `rule_name`.

`ProcessInfo.to_wire` returns the `processes list` JSON form; the `started` attribute is unchanged.

---

## Files
`record-session record` and `record_scenario` write recording version 2:
- `started_at` becomes `start-time`, a UTC `Z` string at second precision, at the top level and in each step.
- Steps rename `exit_code`, `request_body`, `video_offset`, and `playback_offset` to kebab-case.
- Gaps rename `playback_offset` and `playback_duration` to kebab-case.
- `record-session render` and `render_recording` still render version 1 recordings.

Scenario files take `"expect": {"exit-code": 0}`; `exit_code` now fails validation with an error naming `exit-code`.

`agent-files` writes `schema-version` instead of `schema_version` in each skills manifest, such as `.dev-guidelines-skills.json`.
It still reads manifests with `schema_version`, so existing skills directories keep working.
Older `agent-files` versions read the new manifests as malformed and fall back to the legacy skill list.
Tool definitions accept both key spellings; the config spec and error messages now use kebab-case, such as `target-file`.
