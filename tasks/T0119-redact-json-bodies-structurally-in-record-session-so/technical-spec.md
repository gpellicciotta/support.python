## Technical Specifications

### Behavior
- A step's `output`, `request-body`, or non-secret header value whose text, minus terminal escapes, parses as a JSON object or array is redacted structurally.
- Values under keys matching the secret-key pattern become the string `"[redacted]"` when they are strings, objects, or arrays.
- Numbers, booleans, and nulls stay, also under secret keys, since they hold no credential.
- Other strings and all keys get the text rules: literals, credentials, URL hosts, machine paths, and hosts.
- The result is serialized back: indented by two spaces when the original spanned lines, else on one line.
- The original CRLF, LF, or CR line endings and surrounding whitespace are kept, and non-ASCII text is not escaped.
- Text that does not parse as a JSON object or array keeps the text rules.

### Declared Files
- src/support_python/recording.py
- tests/test_recording.py
- docs/specs/scenario-recording.md
- CHANGELOG.md

### Tests
- Unit: a body with a token, a nested object and a null under secret keys, a number under a secret-looking key, and a machine path stays valid JSON.
- Unit: multi-line CRLF and CR documents keep their indent and line endings; a one-line document stays on one line.
- Unit: a REST step's request body, response output, and JSON header value are redacted structurally.
- Unit: text that is not a JSON object or array keeps the text rules.
- Integration: the installed `record-session record` of a local REST server records a valid JSON response with redacted secrets.

Completion check: `python scripts/devops.py check` passes, and recorded JSON bodies parse after redaction.

Size estimate: 4 files, 160 lines
