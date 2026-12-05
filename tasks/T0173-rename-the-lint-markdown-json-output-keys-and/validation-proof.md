## Walkthrough & Validation

### Summary
- `check` and `fix` JSON use `files-checked` and `dry-run`; issue objects and `LintIssue.to_dict` use `rule-id` and `rule-name`.
- `rules` shows scopes with dashes, such as `code-fence`, in text and JSON; plugin `scope` values are unchanged.
- The JSON output spec, tool reference, migration guide, and CHANGELOG list the renames.
- `tests/test_markdown_plugins.py` holds the existing `rules` tests, so the scope assertions went there.

### Red phase
With the two source files stashed, `python -m pytest tests/tools/test_lint_markdown.py tests/test_markdown_plugins.py -m "slow or not slow" -q -p no:cacheprovider` (exit 1); distinct error, failure, and summary lines:

```text
[... 22 lines omitted ...]
E           KeyError: 'files-checked'
[... 16 lines omitted ...]
E           AssertionError: {'files_checked': 1, 'issues': []} != {'files-checked': 1, 'issues': []}
[... 20 lines omitted ...]
E           AssertionError: {'dry_run': False, 'files_checked': 1, 'fixed': [], 'issues': []} != {'dry-run': False, 'files-checked': 1, 'fixed': [], 'issues': []}
[... 25 lines omitted ...]
E           KeyError: 'dry-run'
[... 14 lines omitted ...]
E           AssertionError: {'dry_run': False, 'files_checked': 0, 'fixed': [], 'issues': []} != {'dry-run': False, 'files-checked': 0, 'fixed': [], 'issues': []}
[... 25 lines omitted ...]
E           AssertionError: Items in the first set but not the second:
[... 25 lines omitted ...]
E       AssertionError: assert {'path': 'a.m... 'MD005', ...} == {'path': 'a.m... 'MD005', ...}
[... 35 lines omitted ...]
E       AssertionError: assert {'MD012': 'do...ocument_post'} == {'MD012': 'do...ocument-post'}
[... 2 lines omitted ...]
E         [0m{[33m'[39;49;00m[33mMD011[39;49;00m[33m'[39;49;00m: [33m'[39;49;00m[33mraw_line[39;49;00m[33m'[39;49;00m}[90m[39;49;00m != [0m{[33m'[39;49;00m[33mMD011[39;49;00m[33m'[39;49;00m: [33m'[39;49;00m[33mraw-line[39;49;00m[33m'[39;49;00m}[90m[39;49;00m
E         [0m{[33m'[39;49;00m[33mMD012[39;49;00m[33m'[39;49;00m: [33m'[39;49;00m[33mdocument_pre[39;49;00m[33m'[39;49;00m}[90m[39;49;00m != [0m{[33m'[39;49;00m[33mMD012[39;49;00m[33m'[39;49;00m: [33m'[39;49;00m[33mdocument-pre[39;49;00m[33m'[39;49;00m}[90m[39;49...
[... 26 lines omitted ...]
E       AssertionError: assert 'code_fence' == 'code-fence'
[... 20 lines omitted ...]
E       KeyError: 'files-checked'
[... 3 lines omitted ...]
FAILED tests/tools/test_lint_markdown.py::TestCLIAndMain::test_check_format_json_outputs_only_json_on_stdout
FAILED tests/tools/test_lint_markdown.py::TestCLIAndMain::test_check_format_json_clean_directory_outputs_empty_issues_and_exits_zero
FAILED tests/tools/test_lint_markdown.py::TestCLIAndMain::test_fix_format_json_clean_directory_exits_zero_with_empty_lists
FAILED tests/tools/test_lint_markdown.py::TestCLIAndMain::test_fix_dry_run_format_json_lists_planned_fixes_and_writes_nothing
FAILED tests/tools/test_lint_markdown.py::TestCLIAndMain::test_fix_format_json_without_markdown_files_emits_empty_document
FAILED tests/tools/test_lint_markdown.py::TestCLIAndMain::test_fix_format_json_lists_fixed_files_and_remaining_issues
FAILED tests/tools/test_lint_markdown.py::test_lint_issue_to_dict_uses_kebab_case_keys
FAILED tests/test_markdown_plugins.py::test_rules_action_emits_json - Asserti...
FAILED tests/test_markdown_plugins.py::test_rules_action_lists_builtin_and_plugin_rules_as_text
FAILED tests/tools/test_lint_markdown.py::TestEndToEnd::test_script_entry_point_json_output_and_legacy_config_warning
10 failed, 79 passed, 2 subtests passed in 4.10s
```

### Green phase
`python scripts/devops.py check` (exit 0): lint, format, fast suite, slow suite, and build.

```text
All checks passed!
[... 2 lines omitted ...]
184 files already formatted
[... 26 lines omitted ...]
1323 passed, 10 skipped, 181 subtests passed in 12.99s
[... 16 lines omitted ...]
======================= 199 passed, 3 skipped in 45.56s =======================
[... 346 lines omitted ...]
Successfully built support_python-4.0.0rc0.tar.gz and support_python-4.0.0rc0-py3-none-any.whl
```

`lint-markdown check --offline docs` (exit 0):

```text
All 34 markdown files passed linting.
```
