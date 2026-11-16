## Walkthrough & Validation

The `version` action now exits 2 on positional arguments and suggests `versions` when registered.

### Failing tests before the implementation
Command: `python scripts/devops.py test tests/test_cli.py -- -k version` (exit code 1)

```
>           self.assertEqual(harness.run(["version", "3.4.0-pre"]), 2)
E           AssertionError: 0 != 2
tests\test_cli.py:258: AssertionError
FAILED tests/test_cli.py::ToolHarnessUnitTests::test_version_error_suggests_versions_action_when_registered
FAILED tests/test_cli.py::ToolHarnessUnitTests::test_version_rejects_positional_arguments
2 failed, 9 passed, 3 subtests passed in 4.95s
**[ERROR]** Finished devops test in 6.1s with status: failed
```

### Full check after the implementation
Command: `python scripts/devops.py check` (exit code 0)

```
All checks passed!
1293 passed, 5 skipped, 181 subtests passed in 15.48s
============================ 178 passed in 54.40s =============================
```

### Targeted tests after the final test edit
Command: `python scripts/devops.py test tests/test_cli.py tests/test_devops_cli.py` (exit code 0)

```
86 passed, 18 subtests passed in 3.29s
```
