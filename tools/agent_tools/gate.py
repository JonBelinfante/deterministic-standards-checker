#!/usr/bin/env python3
# python-kind: script
"""Run a flavour's quality gates and report them in a fixed form.

Usage:
    python3 -B -m tools.agent_tools.gate FLAVOUR GATE...
        [--root DIR] [--jobs N]

With --jobs N, up to N gates run at once. The report is the same, with
the gates in the order of their names, whatever N is. With --root, the
gates run in another checkout, such as an agent's worktree. The
changelog gate, and the complexity gate of a flavour that
uses the shared tool, are refused there, because they would run that
checkout's copy of tools/.

The gates are architecture, branch, build, changelog, complexity, docs,
golden, run and test. The report is JSON on standard output. A gate
that builds writes to a temporary folder, and the docs gate only
compares, so no gate changes a tracked file of the flavour.

Exit codes:
    0  every gate passed.
    1  a gate failed.
    2  an unknown flavour or gate, or a gate the flavour does not have.
    3  a gate could not run, so there is no answer for it.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import shutil
import sys
import tempfile

from tools import t as runner
from tools.agent_tools import common, events

ROOT = Path(__file__).resolve().parents[2]
SECONDS = 1800
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
MAX_FAILURES = 5
MAX_ITEMS = 20
MAX_SHOWN = 200
DASH_B = "-B"
DASH_M = "-m"
UNITTEST = "unittest"
CODE = "exit_code"
PASSED = "passed"
CHANGELOG = "changelog"
COMPLEXITY = "complexity"
OWN_COMPLEXITY = "py-complexity"
GATE = "gate"
TEST = "test"
RAN_FIELD = "ran"

RAN = re.compile(r"^Ran (\d+) tests? in", re.MULTILINE)
CLOSING = re.compile(r"^FAILED \((.*)\)$", re.MULTILINE)
FAILURES = re.compile(r"failures=(\d+)")
ERRORS = re.compile(r"errors=(\d+)")
ARC = re.compile(r"^\S+:\d+ -> -?\d+$", re.MULTILINE)
ARCS = re.compile(r"^(\d+) possible.* (\d+) not taken", re.M)
LINES = re.compile(r"^(\d+) executable lines, (\d+) not run", re.M)
OUTPUT = "output"
OVER = re.compile(r"^\s*\d+  (\S+):\d+  \S+$", re.MULTILINE)
COUNTED = re.compile(r"^\d+ of \d+ functions over \d+$", re.MULTILINE)


@dataclass(frozen=True)
class Context:
    """What one gate needs to know.

    Attributes:
        root: The repository root.
        flavour: The flavour under test.
    """

    root: Path
    flavour: common.Flavour

    @property
    def folder(self) -> Path:
        """The folder of the flavour.

        Returns:
            The full path.
        """
        return self.root / self.flavour.folder


def _run(context: Context, command: Sequence[str], cwd: Path) -> common.Done:
    # The output never carries the path of this machine's checkout.
    done = common.run(command, cwd, SECONDS)
    root = str(context.root)
    text = done.output.replace(f"{root}/", "").replace(root, ".")
    return common.Done(done.code, text)


def _make(context: Context, target: str) -> common.Done:
    return _run(context, ["make", "-s", target], context.folder)


def _module(context: Context, *arguments: str) -> common.Done:
    command = [context.flavour.interpreter, DASH_B, DASH_M, *arguments]
    return _run(context, command, context.folder)


def _first_lines(output: str) -> list[str]:
    kept = [line[:MAX_SHOWN] for line in output.splitlines() if line.strip()]
    return kept[:MAX_FAILURES]


def _count(pattern: re.Pattern[str], text: str) -> int:
    found = pattern.search(text)
    return int(found.group(1)) if found else 0


def _failures(output: str) -> list[dict[str, str]]:
    lines = output.splitlines()
    found = []
    for index, line in enumerate(lines):
        if runner.FAILURE.match(line):
            error = runner.error_line(lines[index + 1:])
            found.append(
                {TEST: line, "error": "".join(error).strip()}
            )
    found.sort(key=lambda item: (item[TEST], item["error"]))
    return found[:MAX_FAILURES]


def _unittest_result(done: common.Done) -> dict[str, object]:
    ran = _count(RAN, done.output)
    closing = "".join(CLOSING.findall(done.output)[-1:])
    failures = _failures(done.output)
    result: dict[str, object] = {
        CODE: done.code,
        PASSED: done.code == 0 and ran > 0,
        "tests": ran,
        "failures": _count(FAILURES, closing),
        "errors": _count(ERRORS, closing),
        "first_failures": failures,
    }
    if not result[PASSED] and not failures:
        result[OUTPUT] = _first_lines(done.output)
    return result


def _test(context: Context) -> dict[str, object]:
    return _unittest_result(_make(context, "py-test"))


def _architecture(context: Context) -> dict[str, object]:
    done = _module(context, UNITTEST, "tests.test_architecture")
    return _unittest_result(done)


def _golden(context: Context) -> dict[str, object]:
    modules = ["tests.test_golden", "tests.test_clauses"]
    done = _module(context, UNITTEST, *modules)
    return _unittest_result(done)


def _branch(context: Context) -> dict[str, object]:
    done = _make(context, "py-branch")
    arcs = ARCS.search(done.output)
    lines = LINES.search(done.output)
    if not arcs or not lines:
        return {CODE: done.code, PASSED: False,
                OUTPUT: _first_lines(done.output)}
    missed = int(arcs.group(2)) + int(lines.group(2))
    return {
        CODE: done.code,
        PASSED: done.code == 0 and missed == 0,
        "arcs": int(arcs.group(1)),
        "arcs_missed": int(arcs.group(2)),
        "lines": int(lines.group(1)),
        "lines_missed": int(lines.group(2)),
        "missed_arcs": sorted(ARC.findall(done.output))[:MAX_ITEMS],
    }


def _plain(done: common.Done) -> dict[str, object]:
    result: dict[str, object] = {CODE: done.code, PASSED: done.code == 0}
    if done.code != 0:
        result[OUTPUT] = _first_lines(done.output)
    return result


def _comfort(context: Context) -> dict[str, object]:
    return _plain(_make(context, "py-run"))


def _docs(context: Context) -> dict[str, object]:
    return _plain(_module(context, "tools.standard_docs", "--check"))


def _build_once(context: Context) -> tuple[common.Done, str]:
    with tempfile.TemporaryDirectory() as folder:
        done = _module(context, "tools.build_zipapp", folder)
        archive = Path(folder) / f"{context.flavour.package}.pyz"
        if done.code != 0 or not archive.is_file():
            return done, ""
        return done, hashlib.sha256(archive.read_bytes()).hexdigest()


def _build(context: Context) -> dict[str, object]:
    checksums = []
    for _ in range(2):
        done, checksum = _build_once(context)
        if not checksum:
            return {CODE: done.code, PASSED: False,
                    OUTPUT: _first_lines(done.output)}
        checksums.append(checksum)
    return {
        CODE: 0,
        PASSED: checksums[0] == checksums[1],
        "sha256": sorted(set(checksums)),
    }


def _shared_complexity(context: Context) -> dict[str, object]:
    command = [sys.executable, DASH_B, "tools/complexity.py"]
    done = _run(context, command, context.root)
    if done.code != 0 or not COUNTED.search(done.output):
        message = "tools/complexity.py did not give its report"
        raise common.CannotRunError(message)
    prefix = f"{context.flavour.folder}/"
    over = sorted(
        line.strip() for line in done.output.splitlines()
        if _is_over(line, prefix)
    )
    return {CODE: done.code, PASSED: not over,
            "over_the_limit": over[:MAX_ITEMS]}


def _is_over(line: str, prefix: str) -> bool:
    found = OVER.match(line)
    return bool(found) and found.group(1).startswith(prefix)


def _complexity(context: Context) -> dict[str, object]:
    if _has_target(context, OWN_COMPLEXITY):
        return _plain(_make(context, OWN_COMPLEXITY))
    return _shared_complexity(context)


def _changelog(context: Context) -> dict[str, object]:
    command = [sys.executable, DASH_B, "tools/changelog_check.py",
               "--base", "origin/main"]
    done = _run(context, command, context.root)
    if done.code not in (EXIT_OK, EXIT_FAILED):
        detail = "".join(_first_lines(done.output)[:1])
        message = f"changelog_check could not compare: {detail}"
        raise common.CannotRunError(message)
    mine = f"changelog_check: {context.flavour.folder}:"
    missing = [line for line in done.output.splitlines()
               if line.startswith(mine)]
    result: dict[str, object] = {CODE: done.code, PASSED: not missing}
    if missing:
        result[OUTPUT] = missing
    return result


GATES: dict[str, Callable[[Context], dict[str, object]]] = {
    "architecture": _architecture,
    "branch": _branch,
    "build": _build,
    CHANGELOG: _changelog,
    COMPLEXITY: _complexity,
    "docs": _docs,
    "golden": _golden,
    "run": _comfort,
    TEST: _test,
}
TARGETS = {"branch": "py-branch", "run": "py-run", TEST: "py-test"}
FILES = {
    "architecture": ["tests/test_architecture.py"],
    "build": ["tools/build_zipapp.py"],
    "docs": ["tools/standard_docs.py"],
    "golden": ["tests/test_golden.py", "tests/test_clauses.py"],
}


def _has_target(context: Context, target: str) -> bool:
    path = context.folder / "Makefile"
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    return any(line.startswith(f"{target}:") for line in text.splitlines())


def _check_elsewhere(context: Context, name: str) -> None:
    shared = name == CHANGELOG or (
        name == COMPLEXITY and not _has_target(context, OWN_COMPLEXITY)
    )
    if shared and context.root != ROOT:
        message = f"the {name} gate cannot be run with --root"
        raise common.UsageError(message)


def available(context: Context) -> list[str]:
    """The gates that a flavour has.

    Args:
        context: The flavour and the checkout to look in.

    Returns:
        The names, sorted.
    """
    return [name for name in sorted(GATES) if _is_available(context, name)]


def _is_available(context: Context, name: str) -> bool:
    try:
        _check_available(context, name)
    except common.UsageError:
        return False
    return True


def _check_available(context: Context, name: str) -> None:
    _check_elsewhere(context, name)
    present = all(
        (context.folder / path).is_file() for path in FILES.get(name, [])
    )
    target = TARGETS.get(name)
    if not present or (target and not _has_target(context, target)):
        message = f"{context.flavour.name} has no {name} gate"
        raise common.UsageError(message)


def _one(context: Context, name: str) -> dict[str, object]:
    interpreter = context.flavour.interpreter
    try:
        if name != CHANGELOG and not shutil.which(interpreter):
            message = f"command not found: {interpreter}"
            raise common.CannotRunError(message)
        with events.timed(ROOT, GATE, gate=name, checkout=context.root.name):
            result = GATES[name](context)
    except common.CannotRunError as error:
        return {GATE: name, PASSED: False, RAN_FIELD: False,
                "problem": str(error)}
    return {GATE: name, RAN_FIELD: True, **result}


def _unavailable(context: Context, names: list[str]) -> str:
    # The first gate that cannot run, with the ones that can.
    for name in names:
        try:
            if name not in GATES:
                message = f"unknown gate {name}"
                raise common.UsageError(message)
            _check_available(context, name)
        except common.UsageError as error:
            valid = ", ".join(available(context))
            return f"{error}. Gates for {context.flavour.name}: {valid}"
    return ""


def _exit_code(results: list[dict[str, object]]) -> int:
    if not all(result[RAN_FIELD] for result in results):
        return EXIT_CANNOT
    if not all(result[PASSED] for result in results):
        return EXIT_FAILED
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Run the gates that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog=GATE, description="Run a flavour's quality gates."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument("gates", nargs="+")
    parser.add_argument("--root", type=Path, default=ROOT, metavar="DIR")
    parser.add_argument("--jobs", type=int, default=1, metavar="N")
    given = sys.argv[1:] if argv is None else argv
    arguments = parser.parse_intermixed_args(given)
    root = ROOT if arguments.root == ROOT else arguments.root.resolve()
    context = Context(root, flavours[arguments.flavour])
    names = sorted(set(arguments.gates))
    problem = _unavailable(context, names)
    if problem:
        print(f"gate: {problem}", file=sys.stderr)
        return EXIT_USAGE
    with ThreadPoolExecutor(max_workers=max(1, arguments.jobs)) as pool:
        results = list(pool.map(lambda name: _one(context, name), names))
    code = _exit_code(results)
    report = {"flavour": arguments.flavour, "gates": results,
              PASSED: code == EXIT_OK}
    sys.stdout.write(common.render(report))
    return code


if __name__ == "__main__":
    sys.exit(main())
