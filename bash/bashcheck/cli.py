# python-kind: library
"""The command line: arguments, calling the orchestrator, writing output,
exit codes. Nothing else.

    bash-check check --root DIR [--config FILE] [--format text|json]
    [--trail FILE] FILE... bash-check rules [--format text|json]
    bash-check explain [--format text|json] RULE-ID bash-check version

Exit codes: 0 every file conforms, 1 at least one does not, 2 usage or
input error, 3 internal error.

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

EXIT_CONFORMS, EXIT_DOES_NOT, EXIT_USAGE, EXIT_INTERNAL = 0, 1, 2, 3


def _parser() -> argparse.ArgumentParser:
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
    check.add_argument("--format", choices=("text", "json"), default="text")
    check.add_argument(
        "--trail",
        metavar="FILE",
        help="also write a record of every rule execution to this file",
    )
    check.add_argument("files", nargs="+", metavar="FILE")

    rules = commands.add_parser(
        "rules", help="list every rule and whether it has code"
    )
    rules.add_argument("--format", choices=("text", "json"), default="text")

    explain = commands.add_parser("explain", help="say what a rule is for")
    explain.add_argument("--format", choices=("text", "json"), default="text")
    explain.add_argument("rule", metavar="RULE-ID")

    commands.add_parser("version", help="print versions")
    return parser


def _parse(
    parser, argv: list[str] | None, stdout: TextIO, stderr: TextIO
) -> tuple:
    """(the arguments, 0), or (None, the exit code) when argparse stopped after writing its message."""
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
    reader: Reader,
    writer: Writer,
    remover: Remover,
) -> int:
    catalogue = Catalogue.load()
    if args.command == "check":
        return _check(args, catalogue, stdout, reader, writer, remover)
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
    writer: Writer = write_file,
    remover: Remover = remove_file,
) -> int:
    """Run the command line and return the exit code. The streams and the
    file reader, writer and remover can be replaced for tests."""
    stdout = stdout if stdout is not None else sys.stdout
    stderr = stderr if stderr is not None else sys.stderr
    parser = _parser()
    args, code = _parse(parser, argv, stdout, stderr)
    if args is None:
        return code
    if args.command is None:
        parser.print_usage(stderr)
        return EXIT_USAGE
    try:
        return _dispatch(args, stdout, stderr, reader, writer, remover)
    except (InputError, config_module.ConfigError) as error:
        print(f"{version.NAME}: {error}", file=stderr)
        return EXIT_USAGE
    except (InternalError, SetupError, CatalogueError) as error:
        print(f"{version.NAME}: internal error: {error}", file=stderr)
        return EXIT_INTERNAL


def _read_config(path: str, reader: Reader) -> config_module.Thresholds:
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
    check_trail_path(args.trail, args.files)  # refused before any work is done
    try:
        remover(
            args.trail
        )  # a run that stops early must leave no trail, not an old one
    except OSError as error:
        raise InputError(
            f"cannot write the trail {args.trail}: {error.strerror or error}"
        ) from error


def _keep_trail(path: str, verdict, writer: Writer) -> None:
    try:
        writer(path, trail.render(verdict).encode("utf-8"))
    except OSError as error:
        raise InputError(
            f"cannot write the trail {path}: {error.strerror or error}"
        ) from error


def _check(
    args,
    catalogue: Catalogue,
    stdout: TextIO,
    reader: Reader,
    writer: Writer,
    remover: Remover,
) -> int:
    if args.trail:
        _clear_trail(args, remover)
    thresholds = (
        _read_config(args.config, reader)
        if args.config
        else config_module.Thresholds()
    )
    sources = load(args.root, args.files, reader)
    verdict = Orchestrator(catalogue, all_rules(), thresholds).check(sources)
    if (
        args.trail
    ):  # only after a complete run, and before the verdict is printed: a trail that cannot be kept is an error
        _keep_trail(args.trail, verdict, writer)
    stdout.write(
        verdict.render_json()
        if args.format == "json"
        else verdict.render_text()
    )
    return EXIT_CONFORMS if verdict.result == "pass" else EXIT_DOES_NOT


def _implemented() -> set:
    return {rule.id for rule in all_rules()}


def _rules(args, catalogue: Catalogue, stdout: TextIO) -> int:
    items = describe.entries(catalogue, _implemented())
    stdout.write(
        describe.list_json(catalogue, items)
        if args.format == "json"
        else describe.list_text(catalogue, items)
    )
    return EXIT_CONFORMS


def _explain(
    args, catalogue: Catalogue, stdout: TextIO, stderr: TextIO
) -> int:
    entry = describe.find(
        describe.entries(catalogue, _implemented()), args.rule
    )
    if entry is None:
        print(
            f"{version.NAME}: no rule {args.rule!r}; `{version.NAME} "
            "rules` lists them",
            file=stderr,
        )
        return EXIT_USAGE
    stdout.write(
        describe.explain_json(entry)
        if args.format == "json"
        else describe.explain_text(entry)
    )
    return EXIT_CONFORMS


def _version(catalogue: Catalogue, stdout: TextIO) -> int:
    stdout.write(describe.version_text(catalogue, len(all_rules())))
    return EXIT_CONFORMS
