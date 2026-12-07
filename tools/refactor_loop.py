#!/usr/bin/env python3
# python-kind: script
"""Drive the refactor of functions over the complexity limit.

Usage:
    python3 -B -m tools.refactor_loop next [--count N]
    python3 -B -m tools.refactor_loop begin FLAVOUR
    python3 -B -m tools.refactor_loop show FILE
    python3 -B -m tools.refactor_loop accept FILE

Run it from the repository root, one file at a time. Everything here is
deterministic. Only the edit between `show` and `accept` is not, and
`accept` judges that edit by local checks alone.

    next    the next files to refactor, most excess first (parsers last)
    begin   save the verdict snapshot that the files of FLAVOUR are
            checked against
    show    the file's listed functions: line span, score and a hint
    accept  check the edit. On a pass tighten the baseline and commit
            the file. On a fail put the file back as it was in git.

The recipe for an edit: the same behaviour; no change to public names,
rule text or messages; named helpers (a predicate for a compound
condition, a function for a loop body, a guard clause for a nested
`if`); stop when every function in the file is at most 8. `accept` runs
tools/refactor_check.py (complexity, the suite, byte-identical
verdicts). Coverage is not run here: run the flavour's branch coverage
once per batch. Commits are local, and nothing is pushed.

Exit codes:
    0  done.
    1  a check failed, or the work tree is not ready.
    2  a usage error.
"""

from __future__ import annotations

import ast
from collections.abc import Sequence
from pathlib import Path
import subprocess
import sys

from tools import complexity, refactor_check

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOTS = ROOT / ".git" / "refactor"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
GIT_SECONDS = 600
SEPARATOR = "::"
GIT = "git"
FLAVOUR_OF = {"bash/": "bash", "docker-compose/": "docker-compose",
              "docker/": "dockerfile"}
# State machines and parsers: a split there is a design change, so they
# come last and are best done one by one.
PARSERS = ("bash/bashcheck/outline/", "docker-compose/composecheck/yaml/",
           "docker/dockerfilecheck/parser/")
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
DEFAULT_COUNT = 10
LONG_FUNCTION = 31
DEEP_LOOPS = 3
LONG_CHAIN = 3
WIDE_CONDITION = 3
USAGE = ("usage: refactor_loop.py next [--count N] | begin FLAVOUR | "
         "show FILE | accept FILE")


class FlavourError(Exception):
    """A file is not in a flavour."""


def flavour_of(path: str) -> str:
    """Find the flavour that a file belongs to.

    Args:
        path: The path relative to the repository.

    Returns:
        The flavour.

    Raises:
        FlavourError: The file is not in a flavour's package or tools.
    """
    for prefix, flavour in FLAVOUR_OF.items():
        if path.startswith(prefix):
            return flavour
    raise FlavourError(
        f"refactor_loop: {path} is not in a flavour (only the packages "
        "and tools of a flavour are looped)"
    )


def ranked(baseline: dict[str, int]) -> list[tuple[str, int, int]]:
    """Rank the files that hold listed functions.

    Args:
        baseline: The score of each listed function.

    Returns:
        The file, its excess over the limit and its number of functions,
        with the parsers last and then the most excess first.
    """
    files: dict[str, tuple[int, int]] = {}
    for key, value in baseline.items():
        path = key.split(SEPARATOR, 1)[0]
        excess, count = files.get(path, (0, 0))
        files[path] = (excess + value - complexity.LIMIT, count + 1)
    rows = [(path, excess, count) for path, (excess, count) in files.items()]
    return sorted(rows, key=lambda row: (row[0].startswith(PARSERS),
                                         -row[1], row[0]))


def condition_hint(function: ast.AST) -> str:
    """Hint at a compound condition.

    Args:
        function: The function node.

    Returns:
        A hint, or an empty string.
    """
    conditions = [node for node in ast.walk(function)
                  if isinstance(node, ast.BoolOp)
                  and len(node.values) >= WIDE_CONDITION]
    if not conditions:
        return ""
    return (f"{len(conditions)} compound condition(s) of 3+ terms: "
            "extract a named predicate")


def nesting_hint(function: ast.AST) -> str:
    """Hint at loops nested deeply.

    Args:
        function: The function node.

    Returns:
        A hint, or an empty string.
    """
    if loop_depth(function) < DEEP_LOOPS:
        return ""
    return "loops nested 3 deep: extract the inner loop as a helper"


def chain_hint(function: ast.AST) -> str:
    """Hint at a long `if`/`elif` chain.

    Args:
        function: The function node.

    Returns:
        A hint, or an empty string.
    """
    chain = max((elif_length(node) for node in ast.walk(function)
                 if isinstance(node, ast.If)), default=0)
    if chain < LONG_CHAIN:
        return ""
    return (f"an if/elif chain of {chain}: a lookup table or one helper "
            "per branch")


def length_hint(function: ast.AST) -> str:
    """Hint at a long function.

    Args:
        function: The function node.

    Returns:
        A hint, or an empty string.
    """
    lines = function.end_lineno - function.lineno + 1
    if lines <= LONG_FUNCTION:
        return ""
    return f"{lines} lines: split into named steps"


HINTS = (condition_hint, nesting_hint, chain_hint, length_hint)


def hints(function: ast.AST) -> list[str]:
    """Say what the shape of a function suggests.

    This is the deterministic part of choosing a refactor.

    Args:
        function: The function node.

    Returns:
        The hints, or a general one when no shape stands out.
    """
    found = [hint for hint in (each(function) for each in HINTS) if hint]
    return found or ["several branches: guard clauses (return or continue "
                     "early) and one helper per concern"]


def loop_depth(node: ast.AST, depth: int = 0) -> int:
    """Find how deep loops are nested.

    Args:
        node: The node to look in.
        depth: The depth of the loops around it.

    Returns:
        The deepest nesting, not counting functions and classes inside.
    """
    here = depth + isinstance(node, (ast.For, ast.While, ast.comprehension))
    inner = [loop_depth(child, here) for child in ast.iter_child_nodes(node)
             if not isinstance(child, (*FUNCTIONS, ast.ClassDef))]
    return max([here, *inner])


def elif_length(node: ast.If) -> int:
    """Count the branches of an `if`/`elif` chain.

    Args:
        node: The first `if`.

    Returns:
        The number of branches.
    """
    length = 1
    while len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
        node, length = node.orelse[0], length + 1
    return length


def collect(node: ast.AST, prefix: str,
            found: dict[str, ast.AST]) -> None:
    """Collect the functions of a tree by qualified name.

    Args:
        node: The node to look in.
        prefix: The names of the classes and functions around it.
        found: Where the functions are put. A name seen first wins.
    """
    for child in ast.iter_child_nodes(node):
        if isinstance(child, FUNCTIONS):
            found.setdefault(prefix + child.name, child)
            collect(child, prefix + child.name + ".", found)
        elif isinstance(child, ast.ClassDef):
            collect(child, prefix + child.name + ".", found)
        else:
            collect(child, prefix, found)


def show(path: str) -> int:
    """Print the listed functions of a file with a hint for each.

    Args:
        path: The file, relative to the repository.

    Returns:
        The exit code.
    """
    baseline = complexity.read_baseline()
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    nodes: dict[str, ast.AST] = {}
    collect(tree, "", nodes)
    listed = sorted(
        ((key.split(SEPARATOR, 1)[1], value)
         for key, value in baseline.items()
         if key.startswith(path + SEPARATOR)),
        key=lambda item: -item[1],
    )
    for name, value in listed:
        node = nodes[name.split("#")[0]]
        print(f"{value:3d}  {path}:{node.lineno}-{node.end_lineno}  {name}")
        for hint in hints(node):
            print(f"       - {hint}")
    print(f"{len(listed)} listed functions; flavour {flavour_of(path)}")
    return EXIT_OK


def snapshot_path(flavour: str) -> Path:
    """Find where the snapshot of a flavour is kept.

    Args:
        flavour: The flavour.

    Returns:
        The path.
    """
    return SNAPSHOTS / f"{flavour}.json"


def git(*arguments: str, check: bool = False) -> str:
    """Run git in the repository.

    Args:
        *arguments: The arguments of git.
        check: Refuse when git fails.

    Returns:
        What it printed.
    """
    done = subprocess.run([GIT, *arguments], cwd=ROOT, capture_output=True,
                          text=True, check=check, timeout=GIT_SECONDS)
    return done.stdout


def begin(flavour: str) -> int:
    """Save the snapshot that later edits are checked against.

    Args:
        flavour: The flavour.

    Returns:
        The exit code.
    """
    if git("status", "--porcelain").strip():
        print("refactor_loop: commit or stash first, so the snapshot is of "
              "committed code", file=sys.stderr)
        return EXIT_FAILED
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    return refactor_check.main(["save", flavour,
                                str(snapshot_path(flavour))])


def reject(path: str) -> None:
    """Put a rejected file back and keep the edit as a patch.

    Args:
        path: The file, relative to the repository.
    """
    patch = SNAPSHOTS / (Path(path).name + ".rejected.patch")
    patch.write_text(git("diff", "--", path), encoding=ENCODING)
    git("checkout", "--", path, check=True)
    print(f"refactor_loop: rejected; {path} is back as it was in git. "
          f"The edit is kept: `git apply {patch}`, fix, accept again")


def commit_message(path: str) -> str:
    """Write the message of the commit of an accepted file.

    Args:
        path: The file, relative to the repository.

    Returns:
        The message.
    """
    return (f"Refactor {path}: every function at most {complexity.LIMIT}\n\n"
            "Behaviour unchanged: verdicts byte-identical on every sample "
            "file, suite passing (tools/refactor_check.py).\n\n"
            "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")


def accept(path: str) -> int:
    """Check an edit, and commit it or put the file back.

    Args:
        path: The file, relative to the repository.

    Returns:
        The exit code.
    """
    flavour = flavour_of(path)
    snapshot = snapshot_path(flavour)
    if not snapshot.exists():
        print(f"refactor_loop: no snapshot for {flavour}: run `begin "
              f"{flavour}` before the edit", file=sys.stderr)
        return EXIT_FAILED
    if refactor_check.main(["check", flavour, str(snapshot), path]) != 0:
        reject(path)
        return EXIT_FAILED
    complexity.main(["--tighten"])
    baseline = complexity.BASELINE.relative_to(ROOT).as_posix()
    git("add", path, baseline, check=True)
    git("commit", "-q", "-m", commit_message(path), check=True)
    print(f"accepted and committed {path}")
    return EXIT_OK


def next_files(count: int) -> int:
    """Print the next files to refactor.

    Args:
        count: How many to print.

    Returns:
        The exit code.
    """
    for path, excess, functions in ranked(complexity.read_baseline())[:count]:
        print(f"{excess:4d} over  {functions:2d} functions  {path}")
    return EXIT_OK


def run(arguments: Sequence[str]) -> int:
    """Run the command that the arguments name.

    Args:
        arguments: The arguments after the program name.

    Returns:
        The exit code.
    """
    if arguments[:1] == ["next"]:
        wanted = arguments[1:2] == ["--count"]
        return next_files(int(arguments[2]) if wanted else DEFAULT_COUNT)
    actions = {"begin": begin, "show": show, "accept": accept}
    known = len(arguments) == 2 and arguments[0] in actions
    if known and (arguments[0] != "begin"
                  or arguments[1] in refactor_check.FLAVOURS):
        return actions[arguments[0]](arguments[1])
    print(USAGE, file=sys.stderr)
    return EXIT_USAGE


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    try:
        return run(sys.argv[1:] if argv is None else list(argv))
    except FlavourError as error:
        print(error, file=sys.stderr)
        return EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
