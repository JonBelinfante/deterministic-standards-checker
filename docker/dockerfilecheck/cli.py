# python-kind: library
"""The command line and the composition root (PRD section 11).

It is the only place that builds the catalogue, the rules, the deadline
and the orchestrator (design sections 4.1 and 4.3). No option names a
rule or a limit (decision 004).

Exit codes: 0 conforms, 1 does not conform, 2 usage or input error, 3
the checker did not run.
"""

from __future__ import annotations

__all__ = ["build_parser", "main"]

import argparse
from collections.abc import Callable, Sequence
from pathlib import Path
import sys
from typing import TextIO

from dockerfilecheck import sources, verdict
from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.deadline import deadline_factory
from dockerfilecheck.exits import (
    DidNotRunError,
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
    InputError,
)
from dockerfilecheck.orchestrator import Orchestrator
from dockerfilecheck.rules.base import Rule
from dockerfilecheck.rules.registry import RULES
from dockerfilecheck.version import __version__

PROGRAM = "dockerfilecheck"
CHECK = "check"
RULES_COMMAND = "rules"
EXPLAIN = "explain"
VERSION = "version"
TEXT = "text"
JSON = "json"


def build_parser() -> argparse.ArgumentParser:
    """Make the parser of the command line.

    Returns:
        The parser.
    """
    parser = argparse.ArgumentParser(
        prog=PROGRAM,
        description="Check Dockerfiles against the Dockerfile standard.",
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="COMMAND"
    )
    check = commands.add_parser(
        CHECK, help="check files against the Dockerfile standard"
    )
    check.add_argument(
        "--root",
        required=True,
        help="the directory that the file names are relative to",
    )
    check.add_argument(
        "--format",
        choices=(TEXT, JSON),
        default=TEXT,
        help="the output format (default text)",
    )
    check.add_argument(
        "files",
        nargs="+",
        metavar="FILE",
        help="a file to check, relative to the root",
    )
    commands.add_parser(RULES_COMMAND, help="list the rules of the standard")
    explain = commands.add_parser(
        EXPLAIN, help="say what one rule requires and why"
    )
    explain.add_argument("rule", help="a rule ID, for example STRUCT-005")
    commands.add_parser(VERSION, help="print the checker version")
    return parser


def _explain(catalogue: Catalogue, rule_id: str, out: TextIO) -> None:
    # Write what one rule requires and why.
    try:
        info = catalogue.rule(rule_id)
    except KeyError:
        raise InputError(f"there is no rule {rule_id}") from None
    names = [
        f"{key} {catalogue.principles[key].name}" for key in info.principles
    ]
    out.write(f"{info.id}\n")
    out.write(f"Rule: {info.text}\n")
    out.write(f"Why: {info.why}\n")
    out.write(f"Fix: {info.fix}\n")
    out.write(f"Principles: {'; '.join(names)}\n")


def _list_rules(catalogue: Catalogue, out: TextIO) -> None:
    # Write the ID and text of each rule.
    for info in sorted(catalogue.rules, key=lambda rule: rule.id):
        out.write(f"{info.id}  {info.text}\n")


def _check(
    args: argparse.Namespace,
    catalogue: Catalogue,
    rule_classes: Sequence[type[Rule]],
    clock: Callable[[], int] | None,
    out: TextIO,
) -> int:
    # Check the files and write the verdict.
    root = Path(args.root)
    if not root.is_dir():
        raise InputError(f"--root {args.root} is not a directory")
    factory = deadline_factory(clock)
    declared = sources.load(root, args.files, factory)
    rules = [cls() for cls in rule_classes]
    results = Orchestrator(catalogue, rules, factory).check(declared)
    result = verdict.build(
        catalogue,
        results,
        rules_checked=len(rules),
        checker_version=__version__,
        inputs=[source.path for source in declared],
    )
    if args.format == JSON:
        out.write(verdict.render_json(result))
    else:
        out.write(verdict.render_text(result))
    return EXIT_CONFORMS if result.conforms else EXIT_DOES_NOT_CONFORM


def _run(
    args: argparse.Namespace,
    catalogue: Catalogue | None,
    rule_classes: Sequence[type[Rule]] | None,
    clock: Callable[[], int] | None,
    out: TextIO,
) -> int:
    # Run one command, with the packaged catalogue and rules unless
    # others are given.
    if catalogue is None:
        catalogue = Catalogue.load()
    if rule_classes is None:
        rule_classes = RULES
    if args.command == VERSION:
        out.write(f"{PROGRAM} {__version__}\n")
    elif args.command == RULES_COMMAND:
        _list_rules(catalogue, out)
    elif args.command == EXPLAIN:
        _explain(catalogue, args.rule, out)
    else:
        return _check(args, catalogue, rule_classes, clock, out)
    return EXIT_CONFORMS


def _parse(
    argv: Sequence[str] | None,
) -> tuple[argparse.Namespace | None, int]:
    # The arguments and 0, or None and the exit code when argparse has
    # already written its usage message.
    try:
        return build_parser().parse_args(argv), EXIT_CONFORMS
    except SystemExit as exit_request:
        code = exit_request.code
        if not isinstance(code, int):
            code = EXIT_INPUT_ERROR
        return None, code


def main(
    argv: Sequence[str] | None = None,
    *,
    catalogue: Catalogue | None = None,
    rule_classes: Sequence[type[Rule]] | None = None,
    clock: Callable[[], int] | None = None,
    out: TextIO | None = None,
    err: TextIO | None = None,
) -> int:
    """Run the command line and return the exit code.

    The tests give their own catalogue, rules and clock.

    Args:
        argv: The arguments after the program name, or None for those of
            the process.
        catalogue: The catalogue, or None.
        rule_classes: The rule classes, or None.
        clock: A function that gives the time in nanoseconds, or None.
        out: Where the report is written, or None for standard output.
        err: Where faults are written, or None for standard error.

    Returns:
        The exit code.
    """
    out = out if out is not None else sys.stdout
    err = err if err is not None else sys.stderr
    args, code = _parse(argv)
    if args is None:
        return code
    try:
        return _run(args, catalogue, rule_classes, clock, out)
    except InputError as error:
        err.write(f"{PROGRAM}: {error}\n")
        return EXIT_INPUT_ERROR
    except DidNotRunError as error:
        err.write(f"{PROGRAM}: did not run: {error.reason}\n")
        return EXIT_DID_NOT_RUN
