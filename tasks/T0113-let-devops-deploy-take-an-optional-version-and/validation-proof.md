# Walkthrough & Validation

## Deploy tests
Command: `python -m pytest tests/test_devops_deploy.py -n0 -m slow -q`

```text
..............................................                           [100%]
46 passed in 44.65s
```

## Full fast suite
Command: `python -m pytest -q`

```text
.....................u..u..............                                  [100%]
1293 passed, 5 skipped, 181 subtests passed in 16.26s
```

## Lint
Command: `python -m ruff check src tests`

```text
All checks passed!
```

## Integration scenario
`test_deploys_the_tag_from_a_later_commit_and_leaves_the_checkout_untouched` deploys v1.0.0 from a later commit with a dirty tree.
HEAD, status, and branch stay unchanged, and the temporary worktree is removed.
