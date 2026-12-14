#!/usr/bin/env python3
"""Command-line interface for the lint-markdown standalone tool."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Dict, List, NoReturn, Optional, Tuple

from support_python.cli import PROJECT_VERSION, ToolHarness
from support_python.config import SettingsSchema, add_config_actions, resolve_settings
from support_python.logging import CliLogger
from support_python.markdown.lint import DEFAULT_EXCLUDES, LintIssue, MarkdownLinter
from support_python.markdown.lint import discover_markdown_files, find_project_root, parse_rule_codes
from support_python.markdown.plugins import load_plugins
from support_python.markdown.profiles import DEFAULT_CONFIG_FILENAME, LEGACY_CONFIG_FILENAME, LintProfile
from support_python.markdown.profiles import build_schema, profile_from_settings, resolve_config_file
from support_python.markdown.registry import RuleRegistry
from support_python.tables import format_table
from support_python.tools import TOOLS_COPYRIGHT

TOOL_NAME = "lint-markdown"
TOOL_VERSION: str = PROJECT_VERSION
DESCRIPTION = """Automated markdown linter enforcing repository markdown styling guidelines.
Directory walks skip Git-ignored files; files named explicitly are always linted."""
SHORT_USAGE = f"{TOOL_NAME} {{check|fix|rules|config|help|version}} [{{{{path}}}}...] [options]"


def report_argument_error(message: str) -> NoReturn:
    """Log an argument error with the standard severity indicator, then exit with code 2."""
    early_logger = ToolHarness(
        name=TOOL_NAME, description=DESCRIPTION, version=TOOL_VERSION, copyright=TOOLS_COPYRIGHT
    )._extract_early_logger(sys.argv[1:])
    early_logger.error(f"{message}\nUsage: {SHORT_USAGE}; run '{TOOL_NAME} help' for details.")
    early_logger.close()
    sys.exit(2)


def configure_lint_parser(parser: argparse.ArgumentParser) -> None:
    """Add the path arguments and standard error reporting to the 'check' and 'fix' parsers."""
    parser.add_argument("paths", nargs="*", type=Path, help="markdown files or directories to process (default: current directory)")
    parser.parse_args = parser.parse_intermixed_args  # type: ignore[method-assign]
    parser.error = report_argument_error  # type: ignore[method-assign]


def configure_check_parser(parser: argparse.ArgumentParser) -> None:
    """Add the path arguments and '--format' option to the 'check' parser."""
    configure_lint_parser(parser)
    ToolHarness.add_format_option(parser)


def configure_rules_parser(parser: argparse.ArgumentParser) -> None:
    """Add the '--format' option and standard error reporting to the 'rules' parser."""
    ToolHarness.add_format_option(parser)
    parser.error = report_argument_error  # type: ignore[method-assign]


def configure_fix_parser(parser: argparse.ArgumentParser) -> None:
    """Add the path arguments, '--format' option, and '--dry-run' option to the 'fix' parser."""
    configure_lint_parser(parser)
    ToolHarness.add_format_option(parser)
    parser.add_argument("--dry-run", action="store_true", help="report files and issues that would be fixed without writing")


def plural(count: int, noun: str) -> str:
    """Return the count followed by the noun, pluralized when the count is not one."""
    return f"{count} {noun}{'s' if count != 1 else ''}"


def _discover_config_path(input_paths: List[Path], repo_root: Path, logger: Optional[CliLogger] = None) -> Optional[Path]:
    """Locate a '.lint-markdown.json' (or legacy '.markdown-lint.json') file in the target path or project root."""
    dirs: List[Path] = []
    for base in (*input_paths, find_project_root(input_paths[0]), repo_root):
        cand_dir = base.resolve().parent if base.resolve().is_file() else base.resolve()
        if cand_dir not in dirs:
            dirs.append(cand_dir)
    for cand_dir in dirs:
        candidate = cand_dir / DEFAULT_CONFIG_FILENAME
        if candidate.is_file():
            return candidate
        legacy = cand_dir / LEGACY_CONFIG_FILENAME
        if legacy.is_file():
            if logger is not None:
                logger.warn(
                    f"Reading legacy config {legacy}; rename it to {DEFAULT_CONFIG_FILENAME}. "
                    "The legacy filename is removed in v3.0.0."
                )
            return legacy
    return None


def _json_findings(issues: List[LintIssue], repo_root: Path) -> Dict[str, object]:
    """Return the ``issues`` key with the errors, and the ``warnings`` key only when there are warnings."""
    findings: Dict[str, object] = {"issues": [i.to_dict(relative_to=repo_root) for i in issues if i.severity != "WARNING"]}
    warnings = [i.to_dict(relative_to=repo_root) for i in issues if i.severity == "WARNING"]
    if warnings:
        findings["warnings"] = warnings
    return findings


def _emit_json_check(logger: CliLogger, files_checked: int, issues: List[LintIssue], repo_root: Path) -> None:
    """Emit the JSON check payload on stdout."""
    logger.emit_json({"files-checked": files_checked, **_json_findings(issues, repo_root)})


def _emit_json_fix(
    logger: CliLogger,
    dry_run: bool,
    files_checked: int,
    fixed: List[Tuple[Path, List[LintIssue]]],
    issues: List[LintIssue],
    repo_root: Path,
) -> None:
    """Emit the JSON fix payload on stdout: fixed files with their fixes, and the remaining issues."""
    payload = {
        "dry-run": dry_run,
        "files-checked": files_checked,
        "fixed": [
            {
                "path": str(path.relative_to(repo_root) if path.is_relative_to(repo_root) else path),
                "fixes": [issue.to_dict(relative_to=repo_root) for issue in fixes],
            }
            for path, fixes in fixed
        ],
        **_json_findings(issues, repo_root),
    }
    logger.emit_json(payload)


def _report_summary(logger: CliLogger, files_checked: int, issues: List[LintIssue], *, quiet_success: bool = False) -> int:
    """Log how many errors and warnings were found and return the exit code; only errors fail the run."""
    warnings = sum(issue.severity == "WARNING" for issue in issues)
    errors = len(issues) - warnings
    if errors:
        also = f" and {plural(warnings, 'warning')}" if warnings else ""
        logger.warn(f"Found {plural(errors, 'lint issue')}{also} across {files_checked} files.")
        return 1
    if warnings:
        logger.warn(f"All {files_checked} markdown files passed linting with {plural(warnings, 'warning')}.")
    elif not quiet_success:
        logger.info(f"All {files_checked} markdown files passed linting.")
    return 0


def _fixes_for_file(linter: MarkdownLinter, file_path: Path, raw_bytes: bytes, fixed_bytes: bytes) -> List[LintIssue]:
    """Return the issues in the original content that the fixed content no longer reports."""
    after_keys = {(i.line_number, i.column_number, i.rule_id, i.message) for i in linter.lint_content(file_path, fixed_bytes)}
    return [
        i
        for i in linter.lint_content(file_path, raw_bytes)
        if i.fixable or (i.line_number, i.column_number, i.rule_id, i.message) not in after_keys
    ]


def system_config_path() -> Path:
    """Return the system config file location: ``%PROGRAMDATA%/lint-markdown/config.json`` or ``/etc/...``."""
    return SettingsSchema(TOOL_NAME, [], tiers=("system",)).path("system")


def build_settings_schema(project_file: Optional[Path] = None) -> SettingsSchema:
    """Return the declared settings; ``project_file`` is the discovered project file, else ``.lint-markdown.json`` in the cwd."""
    if project_file is None:
        return build_schema(system_path=system_config_path())
    return build_schema(system_path=system_config_path(), project_dir=project_file.parent, project_file=project_file.name)


def plugin_base_dir(schema: SettingsSchema, source: str, project_file: Optional[Path]) -> Path:
    """Return the folder that relative plugin paths resolve against: the folder of the file that listed them."""
    if source == "project" and project_file is not None:
        return project_file.parent
    if source in ("user", "system"):
        return schema.path(source).parent
    return Path.cwd()


def build_linter(
    args: argparse.Namespace, logger: CliLogger, input_paths: List[Path], repo_root: Path
) -> Optional[Tuple[LintProfile, MarkdownLinter, Dict[str, str]]]:
    """Resolve the settings, load plugins, and build the profile and linter, returning None on error.

    The result holds the profile, the linter, and the plugin rule sources.
    """
    cfg_arg = getattr(args, "config", None)
    if cfg_arg is not None and not Path(cfg_arg).resolve().exists():
        logger.error(f"Configuration file does not exist: {cfg_arg}")
        return None
    if cfg_arg is not None:
        resolved_cfg: Optional[Path] = resolve_config_file(Path(cfg_arg).resolve())
    else:
        resolved_cfg = _discover_config_path(input_paths, repo_root, logger=logger)
    schema = build_settings_schema(resolved_cfg)
    try:
        resolved = resolve_settings(
            schema,
            cli={"profile": getattr(args, "profile", None), "link-error-statuses": args.link_error_statuses},
            config_path=resolved_cfg if cfg_arg is not None else None,
            logger=logger,
        )
        values = {name: item.value for name, item in resolved.items() if item.source != "default"}
        registry = RuleRegistry()
        loaded: set[str] = set()
        plugins = resolved["plugins"]
        if not all(entry.strip() for entry in plugins.value):
            raise ValueError(f"'plugins' must be a list of non-empty strings, set by the {plugins.source} source")
        base_dir = plugin_base_dir(schema, plugins.source, resolved_cfg)
        sources = load_plugins([entry.strip() for entry in plugins.value], registry, base_dir=base_dir, loaded=loaded)
        sources.update(load_plugins(getattr(args, "plugin", None) or [], registry, base_dir=repo_root, loaded=loaded))
        profile = profile_from_settings(values, registry)
        linter = MarkdownLinter(
            enabled_rules=parse_rule_codes(args.rules),
            offline=args.offline,
            timeout=args.timeout,
            profile=profile,
            registry=registry,
        )
    except ValueError as exc:
        logger.error(str(exc))
        return None
    return profile, linter, sources


def run_rules(args: argparse.Namespace, logger: CliLogger) -> int:
    """List every registered rule with its scope, fixability, enablement under the active profile, and source."""
    repo_root = Path.cwd()
    setup = build_linter(args, logger, [repo_root], repo_root)
    if setup is None:
        return 2
    _, linter, sources = setup
    rules = [
        {
            "id": rule.rule_id,
            "name": rule.name,
            "scope": rule.scope.replace("_", "-"),
            "fixable": rule.fixable,
            "enabled": linter.is_rule_enabled(rule.rule_id),
            "source": sources.get(rule.rule_id.strip().upper(), "builtin"),
        }
        for rule in linter.registry
    ]
    if getattr(args, "format", "text") == "json":
        logger.emit_json({"rules": rules})
        return 0
    headers = ["id", "name", "scope", "fixable", "enabled", "source"]
    rows = [[("yes" if value else "no") if isinstance(value, bool) else value for value in rule.values()] for rule in rules]
    logger.emit(format_table(headers, rows))
    return 0


def run_lint(args: argparse.Namespace, logger: CliLogger, fix: bool) -> int:
    """Lint the markdown files under the requested paths, fixing safe issues first when asked."""
    repo_root = Path.cwd()
    dry_run = fix and bool(getattr(args, "dry_run", False))
    is_json = getattr(args, "format", "text") == "json"

    for p in args.paths:
        if not p.resolve().exists():
            logger.error(f"Path does not exist: {p}")
            return 2
    input_paths = list(args.paths) or [repo_root]

    setup = build_linter(args, logger, input_paths, repo_root)
    if setup is None:
        return 2
    profile, linter, _ = setup

    excludes = DEFAULT_EXCLUDES + (list(profile.excludes) if profile else []) + (args.exclude or [])
    files = discover_markdown_files(input_paths, repo_root, excludes)
    logger.debug_msg(
        f"Linting {plural(len(files), 'markdown file')} "
        f"(rules: {','.join(sorted(linter.enabled_rules))}; offline: {str(args.offline).lower()}; timeout: {args.timeout}s)"
    )
    if not files:
        if is_json and fix:
            _emit_json_fix(logger, dry_run, 0, [], [], repo_root)
        elif is_json:
            _emit_json_check(logger, 0, [], repo_root)
        else:
            logger.info("No markdown files found to lint.")
        return 0

    total_issues: List[LintIssue] = []
    planned_fixes: List[LintIssue] = []
    fixed_files: List[Tuple[Path, List[LintIssue]]] = []
    files_fixed = 0
    for file_path in files:
        try:
            raw_bytes = file_path.read_bytes()
        except OSError as e:
            logger.error(f"Failed to read {file_path}: {e}")
            return 1
        if fix:
            fixed_bytes = linter.fix_content(file_path, raw_bytes)
            if fixed_bytes != raw_bytes:
                file_fixes = _fixes_for_file(linter, file_path, raw_bytes, fixed_bytes) if (dry_run or is_json) else []
                files_fixed += 1
                planned_fixes.extend(file_fixes)
                fixed_files.append((file_path, file_fixes))
                if not dry_run:
                    file_path.write_bytes(fixed_bytes)
                raw_bytes = fixed_bytes
        if dry_run and not is_json:
            continue
        issues = linter.lint_content(file_path, raw_bytes)
        total_issues.extend(issues)
        if args.verbose and not issues:
            rel = file_path.relative_to(repo_root) if file_path.is_relative_to(repo_root) else file_path
            logger.info(f"OK: {rel}")

    if dry_run:
        if is_json:
            _emit_json_fix(logger, True, len(files), fixed_files, total_issues, repo_root)
        else:
            for issue in planned_fixes:
                logger.emit(issue.format(relative_to=repo_root))
        if files_fixed > 0:
            logger.info(
                f"Dry run: would auto-fix {plural(len(planned_fixes), 'formatting issue')} across {plural(files_fixed, 'file')}."
            )
        else:
            logger.info(f"Dry run: no fixable formatting issues found across {plural(len(files), 'file')}.")
        return 0

    if is_json:
        if fix:
            _emit_json_fix(logger, False, len(files), fixed_files, total_issues, repo_root)
            if files_fixed > 0:
                logger.info(f"Auto-fixed formatting issues in {plural(files_fixed, 'file')}.")
        else:
            _emit_json_check(logger, len(files), total_issues, repo_root)
        return _report_summary(logger, len(files), total_issues, quiet_success=True)

    for issue in total_issues:
        logger.emit(issue.format(relative_to=repo_root))
    if fix and files_fixed > 0:
        logger.info(f"Auto-fixed formatting issues in {plural(files_fixed, 'file')}.")
    return _report_summary(logger, len(files), total_issues)


def get_rules_help() -> str:
    """Return the verbose help section listing every lint rule."""
    width = max(len(name) for name, _ in MarkdownLinter.RULES.values())
    rules = [f"  {rid}  {name:<{width}}  {desc}" for rid, (name, desc) in MarkdownLinter.RULES.items()]
    return "\n".join(
        [
            "Rules:",
            *rules,
            "",
            "Path selection:",
            "  Without paths, lints every markdown file under the current directory.",
            "  Directory walks skip Git-ignored files; files named explicitly are always linted.",
            f"  Default excludes: {', '.join(DEFAULT_EXCLUDES)}",
            "",
            "External link failures (rule MD018):",
            "  Warnings, which keep exit code 0: HTTP 401, 403, 429, and 5xx, timeouts, DNS errors,",
            "  and refused or reset connections. Other failures, such as HTTP 404 and 410, are errors.",
            "  A 429 is retried once when Retry-After asks for at most the link timeout.",
            "  --link-error-statuses (setting 'link-error-statuses') replaces this choice: the named",
            "  statuses are errors, other statuses of 400 or more warn, and 'network' makes connection",
            f"  errors and timeouts errors. Example: {TOOL_NAME} check --link-error-statuses 404,410,500-599,network",
        ]
    )


def build_harness() -> ToolHarness:
    """Build the command-line harness exposing the 'check' and 'fix' actions."""
    harness = ToolHarness(
        name=TOOL_NAME,
        description=DESCRIPTION,
        version=TOOL_VERSION,
        copyright=TOOLS_COPYRIGHT,
        exit_codes={
            1: "lint violations found, or an operational error occurred",
            2: "invalid arguments, syntax errors, or nonexistent paths",
        },
        examples=[
            f"{TOOL_NAME} check",
            f"{TOOL_NAME} check --offline --format json README.md docs",
            f"{TOOL_NAME} check --profile dev-guidelines docs",
            f"{TOOL_NAME} check --rules MD001,MD017 guidelines",
            f"{TOOL_NAME} check --exclude 'archive/*' --log-file lint.log",
            f"{TOOL_NAME} check --link-error-statuses 404,410,500-599,network",
            f"{TOOL_NAME} fix docs",
            f"{TOOL_NAME} fix --dry-run docs",
            f"{TOOL_NAME} fix --format json docs",
            f"{TOOL_NAME} check --plugin rules/no_todo.py docs",
            f"{TOOL_NAME} rules --format json",
            f"{TOOL_NAME} config set disable MD018",
        ],
        detailed_help=get_rules_help(),
    )
    harness.add_global_argument(
        "--exclude", action="append", metavar="GLOB", help="exclude paths matching the glob pattern (repeatable)"
    )
    harness.add_global_argument("--rules", metavar="RULES", help="comma-separated rule codes to check (default: all)")
    harness.add_global_argument("--profile", metavar="PROFILE", help="named lint profile (default or dev-guidelines)")
    harness.add_global_argument(
        "--config", type=Path, metavar="PATH", help=f"{DEFAULT_CONFIG_FILENAME} config file that replaces the discovered files"
    )
    harness.add_global_argument(
        "--plugin",
        action="append",
        metavar="ENTRY",
        help="load extra rules from a plugin '.py' file or dotted module name (repeatable)",
    )
    harness.add_global_argument("--offline", action="store_true", help="skip external link checks (rule MD018)")
    harness.add_global_argument(
        "--timeout", type=float, default=10.0, metavar="SECONDS", help="external link timeout in seconds (default: 10.0)"
    )
    harness.add_global_argument(
        "--link-error-statuses",
        metavar="STATUSES",
        help="external link failures that are errors, such as 404,410,500-599,network; others warn (rule MD018)",
    )
    check_detail = (
        "Lints the markdown files under each path, or under the current directory when no\n"
        "path is given, and prints one line per violation (or a JSON document with --format json).\n"
        "Exits 1 if any violation is found; warnings are printed and counted but keep exit code 0."
    )
    fix_detail = (
        "Rewrites files in-place to normalize line endings, bullet markers, tabs, trailing\n"
        "whitespace, blank lines after subheadings and before lists, and table alignment,\n"
        "then lints the result like 'check'.\n"
        "With --dry-run, lists every file and issue it would fix, writes nothing, and exits 0.\n"
        "With --format json, prints one JSON document with the fixed files, their fixes, and the remaining issues.\n"
        "Exits 1 if violations remain that cannot be fixed automatically."
    )
    harness.add_action(
        "check",
        "lint markdown files and report violations",
        handler=lambda args, logger: run_lint(args, logger, fix=False),
        detail=check_detail,
        usage_suffix="[{{path}}...] [options]",
        configure_parser=configure_check_parser,
    )
    harness.add_action(
        "fix",
        "fix safe formatting issues in-place, then lint",
        handler=lambda args, logger: run_lint(args, logger, fix=True),
        detail=fix_detail,
        usage_suffix="[{{path}}...] [options]",
        configure_parser=configure_fix_parser,
    )
    rules_detail = (
        "Lists every built-in and plugin rule with its scope, whether it is fixable, whether it\n"
        "is enabled under the active profile, and its source ('builtin' or the plugin entry),\n"
        "or a JSON document with --format json."
    )
    harness.add_action(
        "rules",
        "list every rule with its scope, enablement, and source",
        handler=run_rules,
        detail=rules_detail,
        usage_suffix="[options]",
        configure_parser=configure_rules_parser,
    )
    add_config_actions(harness, build_settings_schema())
    return harness


def main(argv: Optional[List[str]] = None) -> int:
    """Parse command-line arguments and execute the requested action."""
    return build_harness().run(argv, extra_startup={"Working directory": str(Path.cwd())})


if __name__ == "__main__":
    sys.exit(main())
