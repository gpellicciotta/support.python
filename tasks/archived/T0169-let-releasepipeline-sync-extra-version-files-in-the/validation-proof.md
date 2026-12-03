# Validation Proof

## Walkthrough & Validation

Command: `python -m pytest -n 0 -m slow tests/test_devops_release_pipeline.py::SyncVersionsTests -q --tb=short` (exit 1)

```text
[... 1 lines omitted ...]
================================== FAILURES ===================================
________ SyncVersionsTests.test_dry_run_plans_sync_without_calling_it _________
tests\test_devops_release_pipeline.py:238: in test_dry_run_plans_sync_without_calling_it
    assert "sync extra version targets to 1.0.0" in self.logger.text()
E   assert 'sync extra version targets to 1.0.0' in 'Release version: v1.0.0\nNext version: v1.0.1-pre\nDry run: True\n[dry-run] Skipping the quality check.\n[dry-run] ed... "Started version 1.0.1-pre after the 1.0.0 release."\n[dry-run] git push origin main\n[dry-run] No changes were made.'
E    +  where 'Release version: v1.0.0\nNext version: v1.0.1-pre\nDry run: True\n[dry-run] Skipping the quality check.\n[dry-run] ed... "Started version 1.0.1-pre after the 1.0.0 release."\n[dry-run] git push origin main\n[dry-run] No changes were made.' = text()
E    +    where text = <tests.test_devops_release_pipeline.RecordingLogger object at 0x000002210B7BA9F0>.text
E    +      where <tests.test_devops_release_pipeline.RecordingLogger object at 0x000002210B7BA9F0> = <tests.test_devops_release_pipeline.SyncVersionsTests testMethod=test_dry_run_plans_sync_without_calling_it>.logger
______ SyncVersionsTests.test_hook_failure_stops_release_commit_and_push ______
tests\test_devops_release_pipeline.py:250: in test_hook_failure_stops_release_commit_and_push
    assert git(self.root, "log", "-1", "--format=%s") == "Initial commit."
E   AssertionError: assert 'Released version 1.0.0.' == 'Initial commit.'
E     
E     - Initial commit.
E     + Released version 1.0.0.
________ SyncVersionsTests.test_sync_stages_component_in_both_commits _________
tests\test_devops_release_pipeline.py:218: in test_sync_stages_component_in_both_commits
    assert git(self.root, "show", "v1.0.0:component.txt") == "1.0.0"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests\test_devops_release_pipeline.py:43: in git
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
C:\Program Files\Python312\Lib\subprocess.py:571: in run
    raise CalledProcessError(retcode, process.args,
E   subprocess.CalledProcessError: Command '['git', 'show', 'v1.0.0:component.txt']' returned non-zero exit status 128.
________ SyncVersionsTests.test_workspace_manifests_are_frozen_in_tag _________
tests\test_devops_release_pipeline.py:268: in test_workspace_manifests_are_frozen_in_tag
    assert '"1.0.0"' in git(self.origin, "show", f"v1.0.0:{path}")
E   assert '"1.0.0"' in '{"version": "1.0.0-pre"}'
E    +  where '{"version": "1.0.0-pre"}' = git(WindowsPath('C:/Users/giova/AppData/Local/Temp/tmp4am8sahb/origin.git'), 'show', 'v1.0.0:packages/words/package.json')
E    +    where WindowsPath('C:/Users/giova/AppData/Local/Temp/tmp4am8sahb/origin.git') = <tests.test_devops_release_pipeline.SyncVersionsTests testMethod=test_workspace_manifests_are_frozen_in_tag>.origin
=========================== short test summary info ===========================
FAILED tests/test_devops_release_pipeline.py::SyncVersionsTests::test_dry_run_plans_sync_without_calling_it
FAILED tests/test_devops_release_pipeline.py::SyncVersionsTests::test_hook_failure_stops_release_commit_and_push
FAILED tests/test_devops_release_pipeline.py::SyncVersionsTests::test_sync_stages_component_in_both_commits
FAILED tests/test_devops_release_pipeline.py::SyncVersionsTests::test_workspace_manifests_are_frozen_in_tag
4 failed, 3 passed in 14.41s
```

Command: `python scripts/devops.py test` (exit 0)

```text
[... 24 lines omitted ...]
...uuu.................................                                  [100%]
1293 passed, 5 skipped, 181 subtests passed in 14.80s
```

Command: `python scripts/devops.py test --slow tests/test_devops_release_pipeline.py` (exit 0)

```text
[... 12 lines omitted ...]
....................................                                     [100%]
============================= 36 passed in 18.89s =============================
```

Command: `.venv/Scripts/lint-markdown check --offline CHANGELOG.md docs/devops.md` (exit 0)

```text
All 2 markdown files passed linting.
```
