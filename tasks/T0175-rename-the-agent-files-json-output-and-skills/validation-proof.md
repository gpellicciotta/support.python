## Walkthrough & Validation

### Summary
- `list --format json` writes `instructions-file` and `skills-dir`; both skills manifest writers write `schema-version`.
- `load_skills_manifest` reads `schema-version` and the old `schema_version`, so existing skills directories keep their ownership.
- Tool definition and marker errors name keys in kebab-case; the config spec documents kebab-case tool keys.
- The installed integration test now uses a kebab-case tool definition, runs `list --format json`, and checks the manifest.
- The JSON output spec's common rules now require kebab-case field names.

### Red phase
With the two source files stashed, `python -m pytest tests/tools/test_agent_files.py -m "slow or not slow" -q -p no:cacheprovider` (exit 1); distinct error, failure, and summary lines:

```text
[... 27 lines omitted ...]
E           AssertionError: {'schema_version': 1, 'source': 'dev-guidelines', 'skills': ['kept-skill']} != {'schema-version': 1, 'source': 'dev-guidelines', 'skills': ['kept-skill']}
[... 21 lines omitted ...]
E               AssertionError: 'malformed' unexpectedly found in "<fake-tool> sync: pruned stale skill 'plan-task-usage'\n<fake-tool> sync: pruned stale skill 'ui-verification'\n**[WARN]**  <fake-tool> malformed C:\\Users\\giova\\AppData\\Local\\Temp\\tmp4rijy0ek\\tool_skills\\.dev-guidelines-skills.json (unexpected manifest structure); assuming the legacy skill list\n"
[... 30 lines omitted ...]
E           AssertionError: {'too[135 chars]tions_file': 'C:\\Users\\giova\\AppData\\Local[114 chars]lls'} != {'too[135 chars]tions-file': 'C:\\Users\\giova\\AppData\\Local[114 chars]lls'}
[... 35 lines omitted ...]
E               AssertionError: "'marker_begin' must be a non-empty string" != "'marker-begin' must be a non-empty string"
[... 24 lines omitted ...]
E               KeyError: 'schema-version'
[... 18 lines omitted ...]
E               AssertionError: "'marker_end' must be a non-empty string" != "'marker-end' must be a non-empty string"
[... 27 lines omitted ...]
E               AssertionError: "tool 'native_skill_discovery' must be a boolean" != "tool 'native-skill-discovery' must be a boolean"
[... 18 lines omitted ...]
E       AssertionError: {'schema_version': 1, 'source': 'plan', 'version'[34 chars]ta']} != {'schema-version': 1, 'source': 'plan', 'version'[34 chars]ta']}
[... 32 lines omitted ...]
E               AssertionError: "tool 'skills_dir' must be a non-empty string or null" != "tool 'skills-dir' must be a non-empty string or null"
[... 27 lines omitted ...]
E               AssertionError: "'review_args' must be a list of non-empty strings" != "'review-args' must be a list of non-empty strings"
[... 27 lines omitted ...]
E               AssertionError: "'legacy_skills_dirs' must be a list of non-empty strings" != "'legacy-skills-dirs' must be a list of non-empty strings"
[... 27 lines omitted ...]
E               AssertionError: "tool definition requires non-empty string 'target_file'" != "tool definition requires non-empty string 'target-file'"
[... 60 lines omitted ...]
E           KeyError: 'schema-version'
[... 3 lines omitted ...]
FAILED tests/tools/test_agent_files.py::SkillPruningTests::test_update_prunes_manifest_listed_skill_missing_from_source
[... 1 lines omitted ...]
FAILED tests/tools/test_agent_files.py::SupportPythonAgentFilesCliTests::test_list_json_output_parses_and_contains_documented_keys
[... 4 lines omitted ...]
FAILED tests/tools/test_agent_files.py::InstallSkillsTests::test_fresh_install_reports_and_writes_manifest
[... 4 lines omitted ...]
FAILED tests/tools/test_agent_files.py::ToolRegistryAndAddedToolTests::test_installed_agent_files_sync_and_check_integration
13 failed, 155 passed, 14 subtests passed in 4.99s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1326 passed, 10 skipped, 190 subtests passed in 13.81s
[... 16 lines omitted ...]
======================= 200 passed, 3 skipped in 45.17s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`.venv/Scripts/lint-markdown check --offline docs/specs/json-output.md docs/specs/config-agent-files.md docs/migration-v4.md CHANGELOG.md` (exit 0):

```text
All 4 markdown files passed linting.
```
