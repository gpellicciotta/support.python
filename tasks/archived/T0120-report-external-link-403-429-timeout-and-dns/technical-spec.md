# T0120 Technical Specification: Lenient External Link Failures

Rule MD018 in `src/support_python/markdown/lint.py` (`_validate_external_url`) now fails on every HTTP status of 400 or
more and every connection error.
Sites that block automated clients (403), rate limits (429) and short network drops then fail repository checks
in files a task never touched, as in modernize T1546 and T1547.

## Behavior
- By default, report these as warnings that do not change the exit code:
  - HTTP 401, 403 and 429, and every 5xx status;
  - timeouts, DNS resolution errors and refused or reset connections.
- Keep other 4xx statuses as errors by default, above all 404 and 410.
- Show warnings in every output format with the URL, file, line and reason, and count them in the summary.
- Retry a 429 once when `Retry-After` asks for at most the link timeout.

## Option
- Add `--link-error-statuses {{statuses}}`: a comma-separated list of HTTP statuses or ranges, such as `403,429,500-599`.
- The statuses it names are errors; other statuses of 400 or more become warnings.
- Add the matching keyword `network` to make connection errors and timeouts errors.
- Add the same setting to the configuration file the tool already reads, following the `configuration-guidelines` skill.
- Document both in the tool's documentation and `--help`, with an example.

## Constraints
- `--offline` keeps skipping external links.
- Keep the per-run URL cache; cache warnings as warnings.
- Follow the `cli-guidelines` and `testing-guidelines` skills; record the change in `CHANGELOG.md`.

### Tests
- Unit: a local HTTP server returning 403, 404, 410, 429 and 503 classifies each status by default and with the option.
- Unit: a DNS failure and a timeout are warnings by default and errors with `network`.
- Integration: `lint-markdown check` over a sample document exits 0 with warnings only, and 1 once the option names them.
