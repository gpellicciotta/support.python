## Technical Specifications
The scenario and recording formats are defined in the repository's scenario recording specification.

### Tests
- Unit: Reject invalid scenarios before execution. Verify terminal timing, timeouts, expectation failures, and output redaction.
- Unit: Match full literals containing host names. Match quoted POSIX and Windows paths with spaces.
- Unit: Verify HTTP error status and cookie redaction. Verify Playwright text dispatch.
- Integration: Run a subprocess, local HTTP request, and Chromium actions through the CLI.
- Integration: Decode a WebM frame after a page reveals sensitive text. Check that the sensitive region is masked and ordinary content remains visible.
