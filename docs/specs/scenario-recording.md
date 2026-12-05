# Scenario Recording Format

## Scenario
Write a UTF-8 Markdown document with one H1 title and one or more H2 steps. Each step has one narration line and one `json` fence. Blank lines outside the fence are ignored.

````markdown
# Check the service

## Check CLI output
Show the status returned by the command.
```json
{
  "cli": ["python", "-c", "print('{\"ready\": true}')"],
  "expect": {
    "exit-code": 0,
    "json": {
      "/ready": true
    }
  }
}
```

## Fetch the status
Read the status endpoint.
```json
{
  "rest": {
    "method": "GET",
    "url": "http://localhost:8000/status"
  },
  "expect": {
    "status": 200
  }
}
```

## Open the status page
Show the status page in Chromium.
```json
{
  "web": {
    "action": "goto",
    "url": "http://localhost:8000/"
  }
}
```
````

- `cli` takes an argument array and runs it from the scenario directory in a POSIX pseudo-terminal. It combines stdout and stderr. Commands must finish without interactive input.
- `rest` takes `method`, `url`, optional string `headers`, and optional `json` request body. It records the HTTP status, headers, and body. Redirects are recorded without following them.
- `web` takes `action` and its arguments. Use `goto` with `url`, `click` or `text` with `selector`, `fill` with `selector` and `value`, or `press` with `selector` and `key`. Web steps share one Chromium page. `text` captures the selected element's visible text.
- `expect` may set `exit-code` to override the default CLI exit code of zero.
  It may set `status` to override the default REST status range of 200–299.
  The old `exit_code` key is rejected with an error naming `exit-code`.
  `json` matches values at RFC 6901 JSON Pointers against the full captured output before redaction. The empty pointer selects the whole value. An execution error or mismatch stops the scenario and preserves the recording through the failed step.
- `redact` optionally lists literal strings to remove throughout the recording. Every step's rules apply to the entire recording, including earlier steps.

## Recording
The recording is one JSON document, written also when a step fails.
Version 2 follows the [JSON Guidelines](https://github.com/gpellicciotta/dev-guidelines/blob/main/guidelines/json-guidelines.md): kebab-case keys and UTC `Z` times.
Times are seconds as decimal numbers; start times are UTC strings at second precision.

```jsonc
{
  "version": 2,
  "title": "Check the service",
  "start-time": "2026-01-15T10:00:00Z",
  "passed": true,
  "duration": 0.34,
  "steps": [
    {
      "title": "Check CLI output",
      "narration": "Show the status returned by the command.",
      "kind": "cli",
      "start-time": "2026-01-15T10:00:00Z",
      "offset": 0.0,
      "duration": 0.021,
      "playback-offset": 0.0,
      "output": "{\"ready\": true}\n",
      "command": "python -c 'print('\"'\"'{\"ready\": true}'\"'\"')'", // optional
      "exit-code": 0, // optional
      "passed": true
    },
    {
      "title": "Fetch the status",
      "narration": "Read the status endpoint.",
      "kind": "rest",
      "start-time": "2026-01-15T10:00:00Z",
      "offset": 0.021,
      "duration": 0.31,
      "playback-offset": 0.021,
      "output": "{\"ready\": true}",
      "method": "GET", // optional
      "url": "http://[redacted]/status", // optional
      "status": 200, // optional
      "headers": [["Content-Type", "application/json"]], // optional
      "passed": true
    }
  ],
  "gaps": [],
  "video": "recording-4f2a9c1e.webm" // optional
}
```

| Field        | Type          | Meaning                                                   |
| :----------- | :------------ | :-------------------------------------------------------- |
| `version`    | integer       | Format version: `2`; the player also reads version `1`    |
| `title`      | string        | Scenario title                                            |
| `start-time` | string        | Start of the run                                          |
| `passed`     | boolean       | `true` when every step passed                             |
| `duration`   | number        | Elapsed seconds of the run                                |
| `steps`      | array[object] | Recorded steps, up to and including the first failed step |
| `gaps`       | array[object] | Pauses longer than the gap threshold                      |
| `video`      | string        | WebM file name next to the recording; only for web steps  |

Step object:

| Field             | Type                 | Meaning                                                           |
| :---------------- | :------------------- | :---------------------------------------------------------------- |
| `title`           | string               | Step heading                                                      |
| `narration`       | string               | Narration line                                                    |
| `kind`            | string               | `cli`, `rest`, or `web`                                           |
| `start-time`      | string               | Start of the step                                                 |
| `offset`          | number               | Seconds from the run start                                        |
| `duration`        | number               | Elapsed seconds of the step                                       |
| `playback-offset` | number               | Seconds from the playback start, with gaps capped                 |
| `output`          | string               | Terminal output, response body, or element text; empty for others |
| `passed`          | boolean              | `true` when the step ran and met its expectations                 |
| `error`           | string               | Why the step failed; only on a failed step                        |
| `command`         | string               | CLI: the shell-quoted argument array                              |
| `exit-code`       | integer              | CLI: exit code; omitted when the command did not finish           |
| `method`          | string               | REST: HTTP method                                                 |
| `url`             | string               | REST: request URL                                                 |
| `request-body`    | string               | REST: JSON request body, indented by two spaces; only when sent   |
| `status`          | integer              | REST: response status; omitted when the request failed            |
| `headers`         | array[array[string]] | REST: response headers as name and value pairs                    |
| `video-offset`    | number               | Web: seconds from page creation, approximating the video position |

Optional fields are omitted when they do not apply, never `null`.
Video offsets approximate the corresponding position in the native video.

Gap object:

| Field               | Type   | Meaning                                        |
| :------------------ | :----- | :--------------------------------------------- |
| `offset`            | number | Seconds from the run start to the pause        |
| `duration`          | number | Real length of the pause in seconds            |
| `playback-offset`   | number | Seconds from the playback start to the pause   |
| `playback-duration` | number | Length of the pause in playback: the threshold |

A gap is time between observed events that exceeds the configured threshold.
Step starts, step ends, and terminal reads count as events.
The playback timeline caps each gap at the threshold.
Wall-clock timestamps, elapsed offsets, and video keep their original timing.

Version 1 used `started_at`, `exit_code`, `request_body`, `video_offset`, `playback_offset`, and `playback_duration`.
Its start times carried microseconds and a `+00:00` offset; the player converts both on rendering.

Text redaction covers credential labels, authentication and cookie headers, URL hosts and user information, absolute paths, and explicit literals. Use explicit literals for unlabelled secrets or host aliases.

An output, request body, or header value holding a JSON object or array is redacted structurally and stays valid JSON:
- A string, object, or array under a secret-looking key, such as `csrf-token` or `api-key`, becomes the string `"[redacted]"`.
- Numbers, booleans, and nulls stay, also under secret-looking keys.
- Other strings and all keys get the text rules.
- The document keeps its one-line or two-space-indented layout, its line endings, and its surrounding whitespace.

Chromium masks elements containing matching DOM text, including matches spanning adjacent elements. It also masks password controls and matching form values. Masked elements retain their layout and the original values used by actions and expectations. Masks apply before capture and update as the document changes. The WebM retains native timing. Keep sensitive content out of raster images, canvas, embedded video, CSS-generated text, and closed shadow roots.

## Offline Player
Use `record-session render` or `render_recording_file` to export any recording as a single self-contained HTML file that opens directly from disk without network access.

- CLI steps render in a terminal panel with exit status.
- REST steps render request and response cards with progress, status, headers, and formatted JSON output.
- Web steps embed any recorded WebM video with interactive step markers.
- Marked gaps display a waiting card during playback.
- Controls include Play/Pause (`Space` or `k`), Step (`n` or `ArrowRight`), Back (`p` or `ArrowLeft`), speed (`[` / `]`), chapter navigation, narration captions, and light/dark/system themes (`t`).
