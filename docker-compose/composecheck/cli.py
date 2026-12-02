# python-kind: library
"""The command line (PRD section 11) and the composition root: the only place that builds the catalogue, the rules, the
deadline and the orchestrator (design sections 4.1 and 4.3).

Exit codes: 0 conforms, 1 does not conform, 2 usage or input error, 3 the checker did not run.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path, PurePosixPath
import sys
from typing import Sequence, TextIO

from composecheck import sources, verdict
from composecheck.catalogue import Catalogue
from composecheck.deadline import deadline_factory
from composecheck.exits import (
    EXIT_CONFORMS,
    EXIT_DID_NOT_RUN,
    EXIT_DOES_NOT_CONFORM,
    EXIT_INPUT_ERROR,
    DidNotRun,
    InputError,
)
from composecheck.orchestrator import Orchestrator
from composecheck.rules.registry import RULES
from composecheck.schema.pin import COMMIT, SHA256
from composecheck.version import __version__


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="composecheck",
        description="Check Docker Compose files against the Compose standard."
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="COMMAND"
    )

    check = commands.add_parser(
        "check", help="check files against the Compose standard"
    )
    check.add_argument(
        "--root",
        required=True,
        help="the directory that the file names are relative to"
    )
    check.add_argument("--env-file", dest="env_file", default=None,
                       help=
                           "an env file for every file, relative to the root "
                           "(default: .env, then default.env, beside each "
                           "file)"
                   )
    check.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="the output format (default text)"
    )
    check.add_argument(
        "files",
        nargs="+",
        metavar="FILE",
        help="a file to check, relative to the root"
    )

    commands.add_parser("rules", help="list the rules of the standard")

    explain = commands.add_parser(
        "explain", help="say what one rule requires and why"
    )
    explain.add_argument("rule", help="a rule ID, for example STRUCT-005")

    commands.add_parser("version", help="print the checker version")
    return parser


def _explain(catalogue: Catalogue, rule_id: str, out: TextIO) -> None:
    try:
        info = catalogue.rule(rule_id)
    except KeyError:
        raise InputError(f"there is no rule {rule_id}")
    names = [
        f"{pid} {catalogue.principles[pid].name}" for pid in info.principles
    ]
    out.write(f"{info.id}\n")
    out.write(f"Rule: {info.text}\n")
    out.write(f"Why: {info.why}\n")
    out.write(f"Fix: {info.fix}\n")
    out.write(f"Principles: {'; '.join(names)}\n")


def _run(args, catalogue: Catalogue, rule_classes, clock, out: TextIO) -> int:
    if args.command == "version":
        out.write(f"composecheck {__version__}\n")
        return EXIT_CONFORMS
    if args.command == "rules":
        for info in sorted(catalogue.rules, key=lambda rule: rule.id):
            out.write(f"{info.id}  {info.text}\n")
        return EXIT_CONFORMS
    if args.command == "explain":
        _explain(catalogue, args.rule, out)
        return EXIT_CONFORMS
    return _check(args, catalogue, rule_classes, clock, out)


def _with_environments(args, root: Path) -> tuple:
    """(the declared files, each with its env file's values; the env files used, as paths)."""
    used, cache, prepared = set(), {}, []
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


def _check(
    args, catalogue: Catalogue, rule_classes, clock, out: TextIO
) -> int:
    root = Path(args.root)
    if not root.is_dir():
        raise InputError(f"--root {args.root} is not a directory")
    declared, used = _with_environments(args, root)
    rules = [cls() for cls in rule_classes]
    results = Orchestrator(
        catalogue, rules, deadline_factory(clock)
    ).check(declared)
    result = verdict.build(
        catalogue,
        results,
        rules_checked=len(rules),
        checker_version=__version__,
        inputs=[source.path for source in declared],
        env_files=sorted(used),
        extra_header={"schemaCommit": COMMIT, "schemaSha256": SHA256},
    )
    out.write(
        verdict.render_json(result)
        if args.format == "json"
        else verdict.render_text(result)
    )
    return EXIT_CONFORMS if result.conforms else EXIT_DOES_NOT_CONFORM


def _parse(argv) -> tuple:
    """(the arguments, 0), or (None, the exit code) when argparse has already written its usage message."""
    try:
        return _parser().parse_args(argv), EXIT_CONFORMS
    except SystemExit as exit_request:
        return None, exit_request.code if isinstance(
            exit_request.code, int
        ) else EXIT_INPUT_ERROR


def main(
    argv: Sequence[str] | None = None,
    *,
    catalogue: Catalogue | None = None,
    rule_classes=None,
         clock=None, out: TextIO | None = None, err: TextIO | None = None
     ) -> int:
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
        err.write(f"composecheck: {error}\n")
        return EXIT_INPUT_ERROR
    except DidNotRun as error:
        err.write(f"composecheck: did not run: {error.reason}\n")
        return EXIT_DID_NOT_RUN
