"""Console entry point for recording Markdown scenarios."""

from __future__ import annotations

from argparse import ArgumentParser, Namespace
import json
from pathlib import Path
from typing import Optional, Sequence

from support_python.cli import PROJECT_VERSION, ToolHarness
from support_python.logging import CliLogger
from support_python.player import render_recording_file
from support_python.recording import ScenarioError, load_scenario, record_scenario, validate_options
from support_python.tools import TOOLS_COPYRIGHT


def _configure(parser: ArgumentParser) -> None:
    parser.add_argument("scenario", type=Path, help="UTF-8 Markdown scenario")
    parser.add_argument("-o", "--output", type=Path, required=True, help="destination JSON recording")
    parser.add_argument("--gap-threshold", type=float, default=2.0, help="maximum playback gap in seconds (default: 2)")
    parser.add_argument("--timeout", type=float, default=30.0, help="execution timeout in seconds (default: 30)")
    parser.add_argument("--dry-run", action="store_true", help="validate the scenario without running or writing")
    ToolHarness.add_format_option(parser)


def _record(args: Namespace, logger: CliLogger) -> int:
    try:
        if args.dry_run:
            validate_options(args.scenario, args.output, args.gap_threshold, args.timeout)
            _, steps = load_scenario(args.scenario)
            result = {"steps": [step.kind for step in steps]}
        else:
            result = record_scenario(args.scenario, args.output, gap_threshold=args.gap_threshold, timeout=args.timeout)
    except (ScenarioError, UnicodeError) as exc:
        logger.error(str(exc))
        return 2
    except OSError:
        logger.error("Could not read the scenario or write the recording.")
        return 1
    if args.format == "json":
        logger.emit_json(result, indent=2)
    elif args.dry_run:
        logger.emit(f"Validated {len(result['steps'])} steps. No actions ran.")
    else:
        status = "passed" if result["passed"] else "failed"
        logger.emit(f"Recorded {len(result['steps'])} steps. Scenario {status}.")
    return 0 if args.dry_run or result["passed"] else 1


def _configure_render(parser: ArgumentParser) -> None:
    parser.add_argument("recording", type=Path, help="recorded JSON session file")
    parser.add_argument("-o", "--output", type=Path, default=None, help="destination HTML player (default: recording stem .html)")
    ToolHarness.add_format_option(parser)


def _render(args: Namespace, logger: CliLogger) -> int:
    target = args.output if args.output is not None else args.recording.with_suffix(".html")
    try:
        result = render_recording_file(args.recording, target)
    except (json.JSONDecodeError, OSError, UnicodeError) as exc:
        logger.error(f"Could not read the recording or write the player: {exc}")
        return 1
    except ValueError as exc:
        logger.error(str(exc))
        return 2
    if args.format == "json":
        logger.emit_json(result, indent=2)
    else:
        logger.emit(f"Rendered {result['steps']} steps to {target}.")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the record-session console tool."""
    harness = ToolHarness(
        name="record-session",
        description="Record CLI, REST, and Chromium actions from a Markdown scenario.",
        version=PROJECT_VERSION,
        copyright=TOOLS_COPYRIGHT,
    )
    harness.add_action(
        "record",
        "Run a scenario and write a recording.",
        _record,
        configure_parser=_configure,
        usage_suffix="{{scenario-path}} --output {{recording-path}} [options]",
    )
    harness.add_action(
        "render",
        "Render a JSON recording as a self-contained HTML player.",
        _render,
        configure_parser=_configure_render,
        usage_suffix="{{recording-path}} [--output {{html-path}}]",
    )
    return harness.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
