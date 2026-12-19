# python-kind: library
"""The command line and the composition root (design 4.1.

PRD section 11).

It is the only place that builds the catalogue, the rules, the deadline
and the orchestrator. No option names a rule or a limit (Python decision
004).

    markdowncheck check --root DIR [--format text|json] FILE...
    markdowncheck rules
    markdowncheck explain RULE
    markdowncheck version

Exit codes: 0 every file conforms, 1 a file does not, 2 a usage or input
error, 3 the checker did not run.
"""

__all__ = ["main"]

import argparse
from collections.abc import Callable, Sequence
from pathlib import Path
import sys
from typing import TextIO

from markdowncheck import catalogue, deadline, sources, verdict, version
from markdowncheck.exits import (
    DidNotRunError,
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
)
from markdowncheck.orchestrator import Orchestrator
from markdowncheck.rules import base, registry

PROGRAM = "markdowncheck"


def make_parser() -> argparse.ArgumentParser:
    """Make the parser of the command line.

    Returns:
        The parser of the command line.
    """
    parser = argparse.ArgumentParser(
        prog=PROGRAM,
        description="Check Markdown files against the Markdown standard.",
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="COMMAND"
    )
    check = commands.add_parser(
        "check", help="check files against the Markdown standard"
    )
    check.add_argument(
        "--root", required=True,
        help="the directory that the file names are relative to",
    )
    check.add_argument(
        "--format", choices=("text", "json"), default="text",
        help="the output format (default text)",
    )
    check.add_argument(
        "files", nargs="+", metavar="FILE",
        help="a file to check, relative to the root",
    )
    commands.add_parser("rules", help="list the rules of the standard")
    explain = commands.add_parser(
        "explain", help="say what one rule requires and why"
    )
    explain.add_argument("rule", help="a rule ID, for example DOC-001")
    commands.add_parser("version", help="print the checker version")
    return parser


def explain(data: catalogue.Catalogue, rule_id: str, out: TextIO) -> None:
    """Write what one rule requires, why, and how to meet it.

    Args:
        data: The data.
        rule_id: The rule id.
        out: Where the report is written.
    """
    try:
        info = data.rule(rule_id)
    except KeyError:
        raise sources.InputError(f"there is no rule {rule_id}") from None
    names = [
        f"{part} {data.principles[part].name}" for part in info.principles
    ]
    out.write(f"{info.id}\n")
    out.write(f"Rule: {info.text}\n")
    out.write(f"Why: {info.why}\n")
    out.write(f"Fix: {info.fix}\n")
    out.write(f"Principles: {'; '.join(names)}\n")


def check(
    args: argparse.Namespace,
    data: catalogue.Catalogue,
    rules: Sequence[base.Rule],
    clock: Callable[[], int] | None,
    out: TextIO,
) -> int:
    """Check the named files and write the verdict.

    Args:
        args: The args.
        data: The data.
        rules: The rules.
        clock: A function that gives the time in nanoseconds.
        out: Where the report is written.

    Returns:
        The exit code: 0 when every file conforms, else 1.
    """
    root = Path(args.root)
    if not root.is_dir():
        raise sources.InputError(f"--root {args.root} is not a directory")
    factory = deadline.factory(clock)
    declared = sources.load(root, args.files, factory)
    results = Orchestrator(data, rules, factory).check(declared)
    result = verdict.build(
        data, results, len(rules), tuple(item.path for item in declared)
    )
    json_format = args.format == "json"
    render = verdict.render_json if json_format else verdict.render_text
    out.write(render(result))
    return EXIT_CONFORMS if result.conforms else EXIT_DOES_NOT_CONFORM


def run(
    args: argparse.Namespace,
    data: catalogue.Catalogue,
    rules: Sequence[base.Rule],
    clock: Callable[[], int] | None,
    out: TextIO,
) -> int:
    """Run the command that was asked for.

    Args:
        args: The args.
        data: The data.
        rules: The rules.
        clock: A function that gives the time in nanoseconds.
        out: Where the report is written.

    Returns:
        The exit code of the command.
    """
    if args.command == "version":
        out.write(f"{PROGRAM} {version.__version__}\n")
    elif args.command == "rules":
        for info in sorted(data.rules, key=lambda rule: rule.id):
            out.write(f"{info.id}  {info.text}\n")
    elif args.command == "explain":
        explain(data, args.rule, out)
    else:
        return check(args, data, rules, clock, out)
    return EXIT_CONFORMS


def parse(argv: Sequence[str] | None) -> tuple[object, ...]:
    """Read the arguments.

    Give them and 0, or None and an exit code.

    Args:
        argv: The arguments after the program name.

    Returns:
        The arguments.
    """
    try:
        return make_parser().parse_args(argv), EXIT_CONFORMS
    except SystemExit as request:
        code = request.code
        return None, code if isinstance(code, int) else EXIT_INPUT_ERROR


def defaults(
    data: catalogue.Catalogue | None, rules: Sequence[base.Rule] | None
) -> tuple[catalogue.Catalogue, Sequence[base.Rule]]:
    """Give the catalogue and the rules, or the packaged ones.

    Args:
        data: The data.
        rules: The rules.

    Returns:
        The catalogue and the rules, or the packaged ones.
    """
    found = data if data is not None else catalogue.Catalogue.load()
    made = rules if rules is not None else registry.all_rules()
    return found, made


FAULTS = (
    sources.InputError,
    DidNotRunError,
    deadline.TimeLimitError,
    catalogue.CatalogueError,
    ValueError,
)


def fault_exit(error: Exception, err: TextIO) -> int:
    """Write what stopped the run and give the exit code.

    Args:
        error: The fault that stopped the run.
        err: Where errors go.

    Returns:
        2 for a fault in the input, 3 when the checker did not run.
    """
    if isinstance(error, sources.InputError):
        err.write(f"{PROGRAM}: {error}\n")
        return EXIT_INPUT_ERROR
    if isinstance(error, DidNotRunError):
        reason = error.reason
    elif isinstance(error, deadline.TimeLimitError):
        reason = str(error)
    else:
        reason = type(error).__name__
    err.write(f"{PROGRAM}: did not run: {reason}\n")
    return EXIT_DID_NOT_RUN


def main(
    argv: Sequence[str] | None = None,
    *,
    data: catalogue.Catalogue | None = None,
    rules: Sequence[base.Rule] | None = None,
    clock: Callable[[], int] | None = None,
    out: TextIO | None = None,
    err: TextIO | None = None,
) -> int:
    """Run the command line and give the exit code.

    Args:
        argv: The arguments after the program name.
        data: The catalogue. By default the one packed with the checker.
        rules: The rules. By default every rule of the registry.
        clock: A clock in nanoseconds. The tests give their own.
        out: Where the verdict goes. By default standard output.
        err: Where errors go. By default standard error.

    Returns:
        0, 1, 2 or 3 (PRD section 11).
    """
    out = out if out is not None else sys.stdout
    err = err if err is not None else sys.stderr
    args, code = parse(argv)
    if args is None:
        return code
    try:
        found, made = defaults(data, rules)
        return run(args, found, made, clock, out)
    except FAULTS as error:
        return fault_exit(error, err)
