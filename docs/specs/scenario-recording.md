# Scenario Recording Format

## Scenario
Write a UTF-8 Markdown document with one H1 title and one or more H2 steps. Each step has one narration line and one `json` fence. Blank lines outside the fence are ignored.

````markdown
# Check the service

## Check CLI output
Show the status returned by the command.
```json
{"cli": ["python", "-c", "print('{\"ready\": true}')"], "expect": {"exit_code": 0, "json": {"/ready": true}}}
```

## Fetch the status
Read the status endpoint.
```json
{"rest": {"method": "GET", "url": "http://localhost:8000/status"}, "expect": {"status": 200}}
```

## Open the status page
Show the status page in Chromium.
```json
{"web": {"action": "goto", "url": "http://localhost:8000/"}}
```
````

- `cli` takes an argument array and runs it from the scenario directory in a POSIX pseudo-terminal. It combines stdout and stderr. Commands must finish without interactive input.
- `rest` takes `method`, `url`, optional string `headers`, and optional `json` request body. It records the HTTP status, headers, and body. Redirects are recorded without following them.
- `web` takes `action` and its arguments. Use `goto` with `url`, `click` or `text` with `selector`, `fill` with `selector` and `value`, or `press` with `selector` and `key`. Web steps share one Chromium page. `text` captures the selected element's visible text.
- `expect` may override the default CLI exit code of zero or the default REST status range of 200–299. `json` matches values at RFC 6901 JSON Pointers against the full captured output before redaction. The empty pointer selects the whole value. An execution error or mismatch stops the scenario and preserves the recording through the failed step.
- `redact` optionally lists literal strings to remove throughout the recording. Every step's rules apply to the entire recording, including earlier steps.

## Recording
The JSON document contains `version` (currently `1`), `title`, `started_at` (UTC ISO 8601), `passed`, `duration`, `steps`, and `gaps`. Web runs that capture video also include a relative `video` filename.

```json
{
  "version": 1,
  "title": "Check the service",
  "started_at": "2026-01-15T10:00:00+00:00",
  "passed": true,
  "duration": 0.021,
  "steps": [
    {
      "title": "Check CLI output",
      "narration": "Show the status returned by the command.",
      "kind": "cli",
      "started_at": "2026-01-15T10:00:00+00:00",
      "offset": 0,
      "duration": 0.021,
      "playback_offset": 0,
      "output": "{\"ready\": true}\n",
      "exit_code": 0,
      "passed": true
    }
  ],
  "gaps": []
}
```

Each step contains `title`, `narration`, `kind`, `started_at`, `offset`, `duration`, `playback_offset`, `output`, and `passed`. CLI steps include `exit_code` when available. REST responses include `status` and `headers`. A failed step includes `error`. Web steps include `video_offset` when a page was created. Video offsets are elapsed seconds from page creation and approximate the corresponding position in the native video.

Each gap contains `offset`, `duration`, `playback_offset`, and `playback_duration`, in seconds. A gap represents time between observed events that exceeds the configured threshold. Step starts, step ends, and terminal reads count as events. The playback timeline caps each gap at the threshold. Wall-clock timestamps, elapsed offsets, and video keep their original timing.

Text redaction covers credential labels, authentication and cookie headers, URL hosts and user information, absolute paths, and explicit literals. Use explicit literals for unlabelled secrets or host aliases.

Chromium masks elements containing matching DOM text, including matches spanning adjacent elements. It also masks password controls and matching form values. Masked elements retain their layout and the original values used by actions and expectations. Masks apply before capture and update as the document changes. The WebM retains native timing. Keep sensitive content out of raster images, canvas, embedded video, CSS-generated text, and closed shadow roots.

## Offline Player
Use `record-session render` or `render_recording_file` to export any recording as a single self-contained HTML file that opens directly from disk without network access.

- CLI steps render in a terminal panel with exit status.
- REST steps render request and response cards with progress, status, headers, and formatted JSON output.
- Web steps embed any recorded WebM video with interactive step markers.
- Marked gaps display a waiting card during playback.
- Controls include Play/Pause (`Space` or `k`), Step (`n` or `ArrowRight`), Back (`p` or `ArrowLeft`), speed (`[` / `]`), chapter navigation, narration captions, and light/dark/system themes (`t`).
