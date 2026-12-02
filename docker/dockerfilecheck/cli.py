"""The command line (PRD section 11) and the composition root: the only place that builds the catalogue, the rules, the
deadline and the orchestrator (design sections 4.1 and 4.3). No option names a rule or a limit (decision 004).

Exit codes: 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run.
"""
import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence, TextIO

from . import sources, verdict
from .catalogue import Catalogue
from .deadline import deadline_factory
from .exits import (
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
    DidNotRunError,
    InputError,
)
from .orchestrator import Orchestrator
from .rules.registry import RULES
from .version import __version__


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dockerfilecheck", description="Check Dockerfiles against the Dockerfile standard.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    check = commands.add_parser("check", help="check files against the Dockerfile standard")
    check.add_argument("--root", required=True, help="the directory that the file names are relative to")
    check.add_argument("--format", choices=("text", "json"), default="text", help="the output format (default text)")
    check.add_argument("files", nargs="+", metavar="FILE", help="a file to check, relative to the root")

    commands.add_parser("rules", help="list the rules of the standard")

    explain = commands.add_parser("explain", help="say what one rule requires and why")
    explain.add_argument("rule", help="a rule ID, for example STRUCT-005")

    commands.add_parser("version", help="print the checker version")
    return parser


def _explain(catalogue: Catalogue, rule_id: str, out: TextIO) -> None:
    try:
        info = catalogue.rule(rule_id)
    except KeyError:
        raise InputError(f"there is no rule {rule_id}")
    names = [f"{pid} {catalogue.principles[pid].name}" for pid in info.principles]
    out.write(f"{info.id}\n")
    out.write(f"Rule: {info.text}\n")
    out.write(f"Why: {info.why}\n")
    out.write(f"Fix: {info.fix}\n")
    out.write(f"Principles: {'; '.join(names)}\n")


def _run(args, catalogue: Catalogue, rule_classes, clock, out: TextIO) -> int:
    if args.command == "version":
        out.write(f"dockerfilecheck {__version__}\n")
        return EXIT_CONFORMS
    if args.command == "rules":
        for info in sorted(catalogue.rules, key=lambda rule: rule.id):
            out.write(f"{info.id}  {info.text}\n")
        return EXIT_CONFORMS
    if args.command == "explain":
        _explain(catalogue, args.rule, out)
        return EXIT_CONFORMS
    return _check(args, catalogue, rule_classes, clock, out)


def _check(args, catalogue: Catalogue, rule_classes, clock, out: TextIO) -> int:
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
    out.write(verdict.render_json(result) if args.format == "json" else verdict.render_text(result))
    return EXIT_CONFORMS if result.conforms else EXIT_DOES_NOT_CONFORM


def _parse(argv) -> tuple:
    """(the arguments, 0), or (None, the exit code) when argparse has already written its usage message."""
    try:
        return _parser().parse_args(argv), EXIT_CONFORMS
    except SystemExit as exit_request:
        return None, exit_request.code if isinstance(exit_request.code, int) else EXIT_INPUT_ERROR


def main(argv: Optional[Sequence[str]] = None, *, catalogue: Optional[Catalogue] = None, rule_classes=None,
         clock=None, out: Optional[TextIO] = None, err: Optional[TextIO] = None) -> int:
    """Run the command line and return the exit code. The arguments after the program name are `argv`.

    `catalogue`, `rule_classes` and `clock` default to the packaged ones; the tests give their own.
    """
    out = out if out is not None else sys.stdout
    err = err if err is not None else sys.stderr
    args, code = _parse(argv)
    if args is None:
        return code
    try:
        return _run(
            args,
            catalogue if catalogue is not None else Catalogue.load(),
            rule_classes if rule_classes is not None else RULES,
            clock,
            out,
        )
    except InputError as error:
        err.write(f"dockerfilecheck: {error}\n")
        return EXIT_INPUT_ERROR
    except DidNotRunError as error:
        err.write(f"dockerfilecheck: did not run: {error.reason}\n")
        return EXIT_DID_NOT_RUN
