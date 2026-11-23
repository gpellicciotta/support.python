## Technical Specifications

### Problem
`ReleasePipeline._plan` in `src/support_python/devops/release.py` freezes `CHANGELOG.md` and one manifest.
It runs `git add CHANGELOG.md {{manifest}}` and commits `Released version {{release}}.`.
It then builds, tags, pushes, and publishes before `_sync_versions` runs with the next development version.
An npm workspace monorepo therefore tags a commit where workspace manifests and `package-lock.json` still carry `-pre`.
Its publish workflow (`npm publish --workspaces --include-workspace-root`) then publishes those workspaces at `-pre`.
Release assets built after the freeze also include `-pre` workspace tarballs.

### Required Behavior
- Before the release commit, the pipeline calls the version-sync hook with the release version, such as `3.0.1`.
- The pipeline stages the returned repository-relative paths in the release commit, next to `CHANGELOG.md` and the manifest.
- A hook exception stops the release before the release commit, tag, push, or publication.
- Dry runs list the freeze-time sync step without invoking the hook, as they already do for the development step.
- The development-version call after publication keeps its current behavior.
- Decide whether to reuse `Project.sync_versions` for both calls or add a separate hook, such as `sync_release_versions`.
  Reusing it changes behavior for existing overrides, which then also run at freeze; record the decision in the task file.
- Optional: offer `NodeProject` a built-in workspace sync that reads `workspaces` from `package.json` and updates the lock file.
  Split it into its own task if it pushes this task past the typical size line.

### Declared Files
- src/support_python/devops/release.py
- src/support_python/devops/projects.py
- src/support_python/devops/cli.py
- tests/test_devops_release_pipeline.py
- docs/devops.md

### Tests
- Unit: a stub hook returning `["packages/words/package.json"]` runs before the release commit, with the release version.
- Unit: the release commit's `git add` includes the returned paths; the development commit still gets the next version.
- Unit: a raising hook stops the plan before `git commit`, `git tag`, and every push.
- Unit: `--dry-run` output lists the freeze-time sync step and never invokes the hook.
- Integration: run the pipeline with `--skip-github-release` against a temporary repo with a bare origin and two npm manifests.
  Assert the tagged commit carries the release version in both manifests.

Completion check: `python scripts/devops.py test` plus `python scripts/devops.py test --slow tests/test_devops_release_pipeline.py`

Size estimate: 5 files, 250 lines
