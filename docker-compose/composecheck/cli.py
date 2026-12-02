# python-kind: library
"""The command line and the composition root (PRD section 11).

This is the only place that builds the catalogue, the rules, the
deadline and the orchestrator (design sections 4.1 and 4.3). The exit
codes are: 0 conforms, 1 does not conform, 2 usage or input error, 3 the
checker did not run.
"""

from __future__ import annotations

__all__ = ["main"]

import argparse
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path, PurePosixPath
import sys
from typing import NamedTuple, TextIO

from composecheck import sources, verdict
from composecheck.catalogue import Catalogue
from composecheck.deadline import deadline_factory
from composecheck.exits import (
    DidNotRunError,
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
    InputError,
)
from composecheck.orchestrator import Orchestrator
from composecheck.rules.base import Rule
from composecheck.rules.registry import RULES
from composecheck.schema.pin import COMMIT, SHA256
from composecheck.version import __version__

ROOT = "--root"
JSON = "json"


class _Context(NamedTuple):
    # What a command works with, besides its arguments.
    catalogue: Catalogue
    rule_classes: Sequence[type[Rule]]
    clock: Callable[[], int] | None
    out: TextIO


def _parser() -> argparse.ArgumentParser:
    # The parser of the command line.
    parser = argparse.ArgumentParser(
        prog="composecheck",
        description="Check Docker Compose files against the Compose standard.",
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="COMMAND"
    )
    check = commands.add_parser(
        "check", help="check files against the Compose standard"
    )
    _add_check_arguments(check)
    commands.add_parser("rules", help="list the rules of the standard")
    explain = commands.add_parser(
        "explain", help="say what one rule requires and why"
    )
    explain.add_argument("rule", help="a rule ID, for example STRUCT-005")
    commands.add_parser("version", help="print the checker version")
    return parser


def _add_check_arguments(check: argparse.ArgumentParser) -> None:
    # The arguments of the `check` command.
    check.add_argument(
        ROOT,
        required=True,
        help="the directory that the file names are relative to",
    )
    check.add_argument(
        "--env-file",
        dest="env_file",
        default=None,
        help=(
            "an env file for every file, relative to the root "
            "(default: .env, then default.env, beside each file)"
        ),
    )
    check.add_argument(
        "--format",
        choices=("text", JSON),
        default="text",
        help="the output format (default text)",
    )
    check.add_argument(
        "files",
        nargs="+",
        metavar="FILE",
        help="a file to check, relative to the root",
    )


def _explain(catalogue: Catalogue, rule_id: str, out: TextIO) -> None:
    # Write what one rule requires and why.
    try:
        info = catalogue.rule(rule_id)
    except KeyError as error:
        raise InputError(f"there is no rule {rule_id}") from error
    names = [
        f"{pid} {catalogue.principles[pid].name}" for pid in info.principles
    ]
    out.write(f"{info.id}\n")
    out.write(f"Rule: {info.text}\n")
    out.write(f"Why: {info.why}\n")
    out.write(f"Fix: {info.fix}\n")
    out.write(f"Principles: {'; '.join(names)}\n")


def _run(args: argparse.Namespace, context: _Context) -> int:
    # Run the command that was asked for.
    out = context.out
    if args.command == "version":
        out.write(f"composecheck {__version__}\n")
        return EXIT_CONFORMS
    if args.command == "rules":
        for info in sorted(context.catalogue.rules, key=lambda rule: rule.id):
            out.write(f"{info.id}  {info.text}\n")
        return EXIT_CONFORMS
    if args.command == "explain":
        _explain(context.catalogue, args.rule, out)
        return EXIT_CONFORMS
    return _check(args, context)


def _with_environments(
    args: argparse.Namespace, root: Path
) -> tuple[list[sources.SourceFile], set[str]]:
    # The declared files, each with its env file's values, and the env
    # files that were used.
    used: set[str] = set()
    cache: dict[str, tuple[str | None, dict[str, str]]] = {}
    prepared = []
    for source in sources.load(root, args.files):
        folder = str(PurePosixPath(source.path).parent)
        if folder not in cache or args.env_file is not None:
            cache[folder] = sources.environment_for(
                root, source.path, args.env_file
            )
        env_path, values = cache[folder]
        if env_path is not None:
            used.add(env_path)
        prepared.append(replace(source, env=values))
    return prepared, used


def _check(args: argparse.Namespace, context: _Context) -> int:
    # Check the declared files and write the verdict.
    root = Path(args.root)
    if not root.is_dir():
        raise InputError(f"{ROOT} {args.root} is not a directory")
    declared, used = _with_environments(args, root)
    rules = [rule_class() for rule_class in context.rule_classes]
    results = Orchestrator(
        context.catalogue, rules, deadline_factory(context.clock)
    ).check(declared)
    result = verdict.build(
        context.catalogue,
        results,
        rules_checked=len(rules),
        checker_version=__version__,
        inputs=[source.path for source in declared],
        env_files=sorted(used),
        extra_header={"schemaCommit": COMMIT, "schemaSha256": SHA256},
    )
    render = (
        verdict.render_json if args.format == JSON else verdict.render_text
    )
    context.out.write(render(result))
    return EXIT_CONFORMS if result.conforms else EXIT_DOES_NOT_CONFORM


def _parse(
    argv: Sequence[str] | None,
) -> tuple[argparse.Namespace | None, int]:
    # The arguments and 0, or None and the exit code when argparse has
    # already written its usage message.
    try:
        return _parser().parse_args(argv), EXIT_CONFORMS
    except SystemExit as exit_request:
        code = exit_request.code
        return None, code if isinstance(code, int) else EXIT_INPUT_ERROR


def _context(
    catalogue: Catalogue | None,
    rule_classes: Sequence[type[Rule]] | None,
    clock: Callable[[], int] | None,
    out: TextIO,
) -> _Context:
    # What a command works with, with the packaged defaults.
    return _Context(
        catalogue if catalogue is not None else Catalogue.load(),
        rule_classes if rule_classes is not None else RULES,
        clock,
        out,
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    catalogue: Catalogue | None = None,
    rule_classes: Sequence[type[Rule]] | None = None,
    clock: Callable[[], int] | None = None,
    out: TextIO | None = None,
    err: TextIO | None = None,
) -> int:
    """Run the command line.

    The catalogue, the rule classes and the clock default to the
    packaged ones; the tests give their own.

    Args:
        argv: The arguments after the program name.
        catalogue: The catalogue.
        rule_classes: The classes of the rules to run.
        clock: A function that gives the time in nanoseconds.
        out: Where the verdict is written.
        err: Where errors are written.

    Returns:
        The exit code.
    """
    out = out if out is not None else sys.stdout
    err = err if err is not None else sys.stderr
    args, code = _parse(argv)
    if args is None:
        return code
    try:
        return _run(args, _context(catalogue, rule_classes, clock, out))
    except InputError as error:
        err.write(f"composecheck: {error}\n")
        return EXIT_INPUT_ERROR
    except DidNotRunError as error:
        err.write(f"composecheck: did not run: {error.reason}\n")
        return EXIT_DID_NOT_RUN
