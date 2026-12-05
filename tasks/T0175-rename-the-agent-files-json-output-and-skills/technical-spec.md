## Technical Specifications

### Behavior
- `list --format json` entries have `tool`, `command`, `available`, `executable`, `version`, `instructions-file`, and `skills-dir`.
- `write_skills_manifest` and `install_skills` write `schema-version` instead of `schema_version`.
- `load_skills_manifest` accepts `schema-version` or `schema_version`; a manifest with neither still counts as malformed.
- `_owned_skill_names` checks only `source`, so plan's manifests keep working unchanged.
- Tool definition errors name keys in kebab-case, such as `tool 'native-skill-discovery' must be a boolean`.
- Tool definitions keep accepting both spellings; the config spec documents the kebab-case keys.
- The `{target_file}` placeholder in `review-args` stays unchanged; it is template syntax, not a JSON key.
- The `n/a` and `not found` sentinel values in `list` stay unchanged.

### Declared Files
- src/support_python/tools/agent_files.py
- src/support_python/tools/agent_files_config.py
- tests/tools/test_agent_files.py
- docs/specs/json-output.md
- docs/specs/config-agent-files.md
- docs/migration-v4.md
- CHANGELOG.md

### Tests
- Unit: `list --format json` returns the kebab-case keys.
- Unit: `sync_tool_skills` and `install_skills` write `schema-version`.
- Unit: a manifest with `schema-version` and one with `schema_version` both drive pruning.
- Unit: an invalid `native-skill-discovery` value raises an error naming the kebab-case key.
- Integration: the installed `agent-files` runs `list --format json` and `sync` with a kebab-case tool definition, then the test checks the keys and the manifest.

Completion check: `python scripts/devops.py check` passes, and the integration test reads only kebab-case keys.

Size estimate: 7 files, 110 lines
