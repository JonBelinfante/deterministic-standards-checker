# python-kind: library
"""The command line: arguments, output and exit codes.

It reads the arguments, calls the orchestrator and writes the output.
Nothing else.

Usage:
    bash-check check --root DIR [--config FILE] [--format text|json]
        [--trail FILE] FILE...
    bash-check rules [--format text|json]
    bash-check explain [--format text|json] RULE-ID
    bash-check version

Exit codes:
    0  every file conforms.
    1  at least one file does not.
    2  a usage or input error.
    3  an internal error. If a rule failed inside the checker, the
       findings of the other rules are still printed, with a note that
       there is no verdict (decision 028).

`--trail FILE` also writes a record of every rule execution (decision
017). It is written only after a complete run, and it is the only file
the checker ever writes.
"""
from __future__ import annotations

__all__ = ["main"]

import argparse
import contextlib
import sys
from typing import TextIO

from bashcheck.catalogue import Catalogue, CatalogueError
import bashcheck.config as config_module
import bashcheck.describe as describe
from bashcheck.orchestrator import InternalError, Orchestrator, SetupError
from bashcheck.rules.registry import all_rules
from bashcheck.sources import (
    InputError,
    Reader,
    Remover,
    Writer,
    check_trail_path,
    load,
    read_file,
    remove_file,
    write_file,
)
import bashcheck.trail as trail
import bashcheck.version as version

EXIT_CONFORMS = 0
EXIT_DOES_NOT = 1
EXIT_USAGE = 2
EXIT_INTERNAL = 3
_FORMAT = "--format"
_JSON = "json"
_TEXT = "text"
_FORMATS = (_TEXT, _JSON)


def _parser() -> argparse.ArgumentParser:
    """Build the parser of the arguments.

    Returns:
        The parser.
    """
    parser = argparse.ArgumentParser(
        prog=version.NAME,
        description="Does this Bash script follow the house standard?",
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")

    check = commands.add_parser("check", help="check files and give a verdict")
    check.add_argument(
        "--root",
        required=True,
        help="paths in the output are relative to this directory",
    )
    check.add_argument(
        "--config", help="a file of `name = integer` thresholds"
    )
    check.add_argument(_FORMAT, choices=_FORMATS, default=_TEXT)
    check.add_argument(
        "--trail",
        metavar="FILE",
        help="also write a record of every rule execution to this file",
    )
    check.add_argument("files", nargs="+", metavar="FILE")

    rules = commands.add_parser(
        "rules", help="list every rule and whether it has code"
    )
    rules.add_argument(_FORMAT, choices=_FORMATS, default=_TEXT)

    explain = commands.add_parser("explain", help="say what a rule is for")
    explain.add_argument(_FORMAT, choices=_FORMATS, default=_TEXT)
    explain.add_argument("rule", metavar="RULE-ID")

    commands.add_parser("version", help="print versions")
    return parser


def _parse(
    parser: argparse.ArgumentParser,
    argv: list[str] | None,
    stdout: TextIO,
    stderr: TextIO,
) -> tuple[argparse.Namespace | None, int]:
    """Parse the arguments.

    Args:
        parser: The parser of the arguments.
        argv: The arguments, or None for those of the process.
        stdout: Where output goes.
        stderr: Where messages go.

    Returns:
        (the arguments, 0), or (None, the exit code) when argparse
        stopped after writing its message.
    """
    try:
        with (
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            return (
                parser.parse_args(sys.argv[1:] if argv is None else argv),
                EXIT_CONFORMS,
            )
    except SystemExit as stop:
        return None, stop.code if isinstance(stop.code, int) else EXIT_USAGE


def _dispatch(
    args,
    stdout: TextIO,
    stderr: TextIO,
    *,
    reader: Reader,
    writer: Writer,
    remover: Remover,
) -> int:
    """Run the command that was asked for.

    Args:
        args: The parsed arguments.
        stdout: Where output goes.
        stderr: Where messages go.
        reader: Reads a file.
        writer: Writes the trail.
        remover: Removes a trail.

    Returns:
        The exit code.
    """
    catalogue = Catalogue.load()
    if args.command == "check":
        return _check(
            args,
            catalogue,
            stdout,
            stderr,
            reader=reader,
            writer=writer,
            remover=remover,
        )
    if args.command == "rules":
        return _rules(args, catalogue, stdout)
    if args.command == "explain":
        return _explain(args, catalogue, stdout, stderr)
    return _version(catalogue, stdout)


def main(
    argv: list[str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
    reader: Reader = read_file,
    *,
    writer: Writer = write_file,
    remover: Remover = remove_file,
) -> int:
    """Run the command line.

    The streams and the file reader, writer and remover can be replaced
    for tests.

    Args:
        argv: The arguments, or None for those of the process.
        stdout: Where output goes, or None for standard output.
        stderr: Where messages go, or None for standard error.
        reader: Reads a file.
        writer: Writes the trail.
        remover: Removes a trail.

    Returns:
        The exit code.
    """
    stdout = stdout if stdout is not None else sys.stdout
    stderr = stderr if stderr is not None else sys.stderr
    parser = _parser()
    args, code = _parse(parser, argv, stdout, stderr)
    if args is None:
        return code
    if args.command is None:
        parser.print_usage(stderr)
        return EXIT_USAGE
    return _guarded(
        args, stdout, stderr, reader=reader, writer=writer, remover=remover
    )


def _guarded(
    args: argparse.Namespace,
    stdout: TextIO,
    stderr: TextIO,
    *,
    reader: Reader,
    writer: Writer,
    remover: Remover,
) -> int:
    try:
        code = _dispatch(
            args, stdout, stderr, reader=reader, writer=writer, remover=remover
        )
    except (InputError, config_module.ConfigError) as error:
        stderr.write(f"{version.NAME}: {error}\n")
        code = EXIT_USAGE
    except (InternalError, SetupError, CatalogueError) as error:
        stderr.write(f"{version.NAME}: internal error: {error}\n")
        code = EXIT_INTERNAL
    return code


def _read_config(path: str, reader: Reader) -> config_module.Thresholds:
    """Read the configuration file.

    Args:
        path: The path of the file.
        reader: Reads a file.

    Returns:
        The thresholds.

    Raises:
        InputError: The file cannot be read.
        ConfigError: The file is not valid.
    """
    try:
        return config_module.parse(reader(path).decode("utf-8"))
    except OSError as error:
        raise InputError(
            f"cannot read configuration {path}: {error.strerror or error}"
        ) from error
    except UnicodeDecodeError as error:
        raise config_module.ConfigError(
            f"configuration {path} is not valid UTF-8"
        ) from error


def _clear_trail(args, remover: Remover) -> None:
    """Check the trail's path and remove an old trail.

    Args:
        args: The parsed arguments.
        remover: Removes a trail.

    Raises:
        InputError: The trail cannot be written.
    """
    check_trail_path(args.trail, args.files)  # refused before any work is done
    # A run that stops early must leave no trail, not an old one.
    try:
        remover(args.trail)
    except OSError as error:
        raise InputError(
            f"cannot write the trail {args.trail}: {error.strerror or error}"
        ) from error


def _keep_trail(path: str, verdict, writer: Writer) -> None:
    """Write the trail of a verdict.

    Args:
        path: The path of the file.
        verdict: The verdict.
        writer: Writes the trail.

    Raises:
        InputError: The trail cannot be written.
    """
    try:
        writer(path, trail.render(verdict).encode("utf-8"))
    except OSError as error:
        raise InputError(
            f"cannot write the trail {path}: {error.strerror or error}"
        ) from error


def _thresholds(path: str | None, reader: Reader) -> config_module.Thresholds:
    return _read_config(path, reader) if path else config_module.Thresholds()


def _check(
    args,
    catalogue: Catalogue,
    stdout: TextIO,
    stderr: TextIO,
    *,
    reader: Reader,
    writer: Writer,
    remover: Remover,
) -> int:
    """Run the `check` command.

    Args:
        args: The parsed arguments.
        catalogue: The rule catalogue.
        stdout: Where output goes.
        stderr: Where messages go.
        reader: Reads a file.
        writer: Writes the trail.
        remover: Removes a trail.

    Returns:
        The exit code.
    """
    if args.trail:
        _clear_trail(args, remover)
    thresholds = _thresholds(args.config, reader)
    sources = load(args.root, args.files, reader)
    verdict = Orchestrator(catalogue, all_rules(), thresholds).check(sources)
    # Only after a complete run, and before the verdict is printed: a
    # trail that cannot be kept is an error.
    if args.trail and not verdict.incomplete:
        _keep_trail(args.trail, verdict, writer)
    stdout.write(
        verdict.render_json()
        if args.format == _JSON
        else verdict.render_text()
    )
    return _exit_code(verdict, stderr)


def _exit_code(verdict, stderr: TextIO) -> int:
    """Give the exit code of a run, naming any rule that failed.

    Args:
        verdict: The verdict.
        stderr: Where messages go.

    Returns:
        The exit code.
    """
    if not verdict.incomplete:
        return EXIT_CONFORMS if verdict.result == "pass" else EXIT_DOES_NOT
    for judged in verdict.files:
        for failure in judged.rule_failures:
            stderr.write(
                f"{version.NAME}: internal error: "
                f"{failure.sentence()} on {judged.path}\n"
            )
    return EXIT_INTERNAL


def _implemented() -> set[str]:
    """Name the rules that have code.

    Returns:
        The IDs.
    """
    return {rule.rule_id for rule in all_rules()}


def _rules(args, catalogue: Catalogue, stdout: TextIO) -> int:
    """Run the `rules` command.

    Args:
        args: The parsed arguments.
        catalogue: The rule catalogue.
        stdout: Where output goes.

    Returns:
        The exit code.
    """
    items = describe.entries(catalogue, _implemented())
    stdout.write(
        describe.list_json(catalogue, items)
        if args.format == _JSON
        else describe.list_text(catalogue, items)
    )
    return EXIT_CONFORMS


def _explain(
    args, catalogue: Catalogue, stdout: TextIO, stderr: TextIO
) -> int:
    """Run the `explain` command.

    Args:
        args: The parsed arguments.
        catalogue: The rule catalogue.
        stdout: Where output goes.
        stderr: Where messages go.

    Returns:
        The exit code.
    """
    entry = describe.find(
        describe.entries(catalogue, _implemented()), args.rule
    )
    if entry is None:
        stderr.write(
            f"{version.NAME}: no rule {args.rule!r}; `{version.NAME} "
            "rules` lists them\n"
        )
        return EXIT_USAGE
    stdout.write(
        describe.explain_json(entry)
        if args.format == _JSON
        else describe.explain_text(entry)
    )
    return EXIT_CONFORMS


def _version(catalogue: Catalogue, stdout: TextIO) -> int:
    """Run the `version` command.

    Args:
        catalogue: The rule catalogue.
        stdout: Where output goes.

    Returns:
        The exit code.
    """
    stdout.write(describe.version_text(catalogue, len(all_rules())))
    return EXIT_CONFORMS
