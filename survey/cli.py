# python-kind: library
"""The command line of the survey.

`python` surveys the files on disk under a root. `history` surveys the
same paths at two commits of a git repository and compares them.
"""

__all__ = ["main", "run_survey"]

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys
from typing import TextIO

from survey import candidates, duplicates, existing, files, history, unused
from survey.report import Survey, as_json, as_markdown


def run_survey(
    root: Path,
    paths: Sequence[str],
    context: Sequence[str],
    entries: Sequence[str],
    limits: duplicates.Thresholds,
) -> Survey:
    """Survey the files under some paths of a root.

    Args:
        root: The declared root.
        paths: The paths whose files are measured.
        context: The paths whose files are read only for references.
        entries: Names that count as used.
        limits: The smallest run that counts as repeated.

    Returns:
        What the survey found.
    """
    modules = files.load(root, list(paths), list(context))
    findings = existing.find(modules)
    reported = frozenset(
        (item.path, item.line) for item in findings
        if item.rule == "PYT-RE-003"
    )
    return Survey(
        modules,
        limits,
        duplicates.find(modules, limits),
        unused.find(modules, entries),
        findings,
        candidates.find(modules, reported),
    )


def make_parser() -> argparse.ArgumentParser:
    """Build the parser of the command line.

    Returns:
        The parser.
    """
    parser = argparse.ArgumentParser(prog="survey", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    survey = commands.add_parser("python", help="survey files on disk")
    survey.add_argument("--root", required=True)
    compare = commands.add_parser("history", help="compare two commits")
    compare.add_argument("--repo", required=True)
    compare.add_argument("--before", required=True)
    compare.add_argument("--after", required=True)
    for command in (survey, compare):
        command.add_argument("--context", action="append", default=[])
        command.add_argument("--entry", action="append", default=[])
        command.add_argument(
            "--min-lines", type=int, default=duplicates.MIN_LINES
        )
        command.add_argument(
            "--min-nodes", type=int, default=duplicates.MIN_NODES
        )
        command.add_argument("--json")
        command.add_argument("--markdown")
        command.add_argument("--title", default="Survey of Python code")
        command.add_argument("paths", nargs="+")
    return parser


def write(text: str, target: str | None, out: TextIO) -> None:
    """Write text to a file, or to `out` when no file is named.

    Args:
        text: The text.
        target: The file, or None.
        out: Where to write when no file is named.
    """
    if target is None:
        out.write(text)
    else:
        Path(target).write_text(text, encoding="utf-8")


def survey_command(args: argparse.Namespace, out: TextIO) -> None:
    """Survey the files on disk and write the results.

    Args:
        args: The arguments.
        out: Standard output.
    """
    limits = duplicates.Thresholds(args.min_lines, args.min_nodes)
    found = run_survey(
        Path(args.root), args.paths, args.context, args.entry, limits
    )
    if args.json is not None:
        write(as_json(found), args.json, out)
    write(as_markdown(found, args.title), args.markdown, out)


def history_command(args: argparse.Namespace, out: TextIO) -> None:
    """Survey two commits and write the comparison.

    Args:
        args: The arguments.
        out: Standard output.
    """
    limits = duplicates.Thresholds(args.min_lines, args.min_nodes)

    def one(root: Path) -> Survey:
        return run_survey(root, args.paths, args.context, args.entry, limits)

    before, after = history.survey_both(
        Path(args.repo), (args.before, args.after),
        [*args.paths, *args.context], one,
    )
    if args.json is not None:
        write(history.as_json(before, after), args.json, out)
    text = history.as_markdown(
        before, after, (args.before, args.after), args.title
    )
    write(text, args.markdown, out)


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    """Run the command line.

    Args:
        argv: The arguments after the program name.
        out: Where results go when no file is named. By default
            standard output.

    Returns:
        0. A survey has no verdict.
    """
    args = make_parser().parse_args(argv)
    target = out if out is not None else sys.stdout
    if args.command == "python":
        survey_command(args, target)
    else:
        history_command(args, target)
    return 0
