# python-kind: library
"""The command line and the composition root (design 4.1.

PRD section 11).

It is the only place that builds the catalogue, the rules, the deadline
and the orchestrator. No option names a rule or a limit (Java decision
004).

    javacheck check --root DIR [--format text|json] [--config FILE]
        [--trail FILE] FILE...
    javacheck rules
    javacheck explain RULE
    javacheck version

Exit codes: 0 every file conforms, 1 a file does not, 2 a usage or input
error, 3 the checker did not run.

`--trail FILE` also writes a record of every rule execution (Java
decision 016). It is written only after a complete run, and it is the
only file the checker ever writes.
"""

__all__ = ["main"]

import argparse
from collections.abc import Callable, Sequence
from pathlib import Path
import sys
from typing import NamedTuple, TextIO

from javacheck import (
    catalogue,
    config,
    deadline,
    sources,
    trail,
    verdict,
    version,
)
from javacheck.exits import (
    DidNotRunError,
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
)
from javacheck.orchestrator import Orchestrator
from javacheck.rules import base, registry

PROGRAM = "javacheck"
FILE = "FILE"


class Setup(NamedTuple):
    """What a command needs besides its arguments.

    Attributes:
        data: The catalogue.
        rules: The rules, built with the limits.
        limits: The thresholds in force.
        clock: A function that gives the time in nanoseconds, or None.
    """

    data: catalogue.Catalogue
    rules: Sequence[base.Rule]
    limits: config.Thresholds
    clock: Callable[[], int] | None


def add_check_arguments(check: argparse.ArgumentParser) -> None:
    """Add the options and the files of the `check` command.

    Args:
        check: The parser of the `check` command.
    """
    check.add_argument(
        "--root",
        required=True,
        help="the directory that the file names are relative to",
    )
    check.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="the output format (default text)",
    )
    check.add_argument(
        "--config",
        metavar=FILE,
        help="a file of `name = integer` lines for the three thresholds",
    )
    check.add_argument(
        "--trail",
        metavar=FILE,
        help="also write a record of every rule execution to this file",
    )
    check.add_argument(
        "files",
        nargs="+",
        metavar=FILE,
        help="a file to check, relative to the root",
    )


def make_parser() -> argparse.ArgumentParser:
    """Make the parser of the command line.

    Returns:
        The parser of the command line.
    """
    parser = argparse.ArgumentParser(
        prog=PROGRAM, description="Check Java files against the Java standard."
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="COMMAND"
    )
    add_check_arguments(
        commands.add_parser(
            "check", help="check files against the Java standard"
        )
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


def check(args: argparse.Namespace, setup: Setup, out: TextIO) -> int:
    """Check the named files and write the verdict.

    Args:
        args: The args.
        setup: The catalogue, the rules, the limits and the clock.
        out: Where the report is written.

    Returns:
        The exit code: 0 when every file conforms, else 1.
    """
    root = Path(args.root)
    if not root.is_dir():
        raise sources.InputError(f"--root {args.root} is not a directory")
    factory = deadline.factory(setup.clock)
    declared = sources.load(root, args.files, factory)
    results = Orchestrator(setup.data, setup.rules, factory).check(declared)
    result = verdict.build(
        setup.data,
        results,
        len(setup.rules),
        tuple(item.path for item in declared),
        setup.limits,
    )
    if args.trail:
        keep_trail(args.trail, setup, result, declared)
    json_format = args.format == "json"
    render = verdict.render_json if json_format else verdict.render_text
    out.write(render(result))
    return EXIT_CONFORMS if result.conforms else EXIT_DOES_NOT_CONFORM


def clear_trail(args: argparse.Namespace) -> None:
    """Check the trail's path and remove an old trail.

    It runs before any work, so a run that stops leaves no old trail.

    Args:
        args: The args.

    Raises:
        sources.InputError: The trail cannot be written.
    """
    name = getattr(args, "trail", None)
    if not name:
        return
    sources.check_trail_path(name, args.root, args.files)
    try:
        sources.remove_trail(name)
    except OSError as error:
        raise trail_error(name, error) from error


def trail_error(name: str, error: OSError) -> sources.InputError:
    """Say that the trail cannot be written, and why.

    Args:
        name: The name of the trail file.
        error: The error of the system.

    Returns:
        The input error, which gives exit 2.
    """
    return sources.InputError(
        f"cannot write the trail {name}: {error.strerror or error}"
    )


def keep_trail(
    name: str,
    setup: Setup,
    result: verdict.Verdict,
    declared: Sequence[sources.Source],
) -> None:
    """Write the trail of a complete run, before the verdict is printed.

    Args:
        name: The name of the trail file.
        setup: The catalogue, the rules, the limits and the clock.
        result: The verdict.
        declared: The input files.

    Raises:
        sources.InputError: The trail cannot be written.
    """
    lineage = trail.Lineage(
        setup.data.sha256,
        {info.id: info.stage for info in setup.data.rules},
        {item.path: item.data for item in declared},
    )
    try:
        sources.write_trail(
            name, trail.render(result, lineage).encode("utf-8")
        )
    except OSError as error:
        raise trail_error(name, error) from error


def run(args: argparse.Namespace, setup: Setup, out: TextIO) -> int:
    """Run the command that was asked for.

    Args:
        args: The args.
        setup: The catalogue, the rules, the limits and the clock.
        out: Where the report is written.

    Returns:
        The exit code of the command.
    """
    if args.command == "version":
        out.write(f"{PROGRAM} {version.__version__}\n")
    elif args.command == "rules":
        for info in sorted(setup.data.rules, key=lambda rule: rule.id):
            out.write(f"{info.id}  {info.text}\n")
    elif args.command == "explain":
        explain(setup.data, args.rule, out)
    else:
        return check(args, setup, out)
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


def read_limits(args: argparse.Namespace) -> config.Thresholds:
    """Read the thresholds from `--config`, or give the defaults.

    Args:
        args: The args.

    Returns:
        The thresholds in force.

    Raises:
        sources.InputError: The configuration file cannot be read, or is
            not valid. No value is printed back.
    """
    name = getattr(args, "config", None)
    if name is None:
        return config.Thresholds()
    try:
        return config.parse(sources.read_config(name))
    except config.ConfigError as error:
        raise sources.InputError(f"--config {name}: {error}") from None


def defaults(
    data: catalogue.Catalogue | None,
    rules: Sequence[base.Rule] | None,
    limits: config.Thresholds,
) -> tuple[catalogue.Catalogue, Sequence[base.Rule]]:
    """Give the catalogue and the rules, or the packaged ones.

    Args:
        data: The data.
        rules: The rules.
        limits: The thresholds the packaged rules are built with.

    Returns:
        The catalogue and the rules, or the packaged ones.
    """
    found = data if data is not None else catalogue.Catalogue.load()
    made = rules if rules is not None else registry.all_rules(limits)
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
        clear_trail(args)
        limits = read_limits(args)
        found, made = defaults(data, rules, limits)
        return run(args, Setup(found, made, limits, clock), out)
    except FAULTS as error:
        return fault_exit(error, err)
