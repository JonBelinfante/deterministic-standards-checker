#!/usr/bin/env python3
# python-kind: script
"""Show whether a rule's golden samples would notice it being wrong.

Usage:
    python3 -B -m tools.agent_tools.mutate FLAVOUR RULE-ID...
        [--root DIR] [--jobs N]

With --root, the rules of another checkout are examined, such as an
agent's worktree, while the tools themselves still run from this one.
For each rule, the checker and the rule's samples are copied to a
temporary folder. First the samples are run under covtrace, to find the
lines and branches of the rule that no sample reaches. Then the rule's
logic is broken in the copy, one small change at a time, and the samples
are run again: a break under which they all still pass has survived.
The rule in the repository is never changed.

With --jobs N, up to N rules are examined at once, each in a copy of its
own. The report is the same, in the order of the rules on the command
line, whatever N is.

Exit codes:
    0  every line and branch was reached and every break was caught.
    1  something was not reached, or a break survived.
    2  an unknown flavour or rule, or a flavour this tool does not
       support.
    3  no answer: the samples do not pass before anything is broken, or
       a program could not be run.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time

from tools.agent_tools import common, events, golden, golden_one

ROOT = Path(__file__).resolve().parents[2]
REPOSITORY = Path(__file__).resolve().parents[2]
COVTRACE = "vendor/python_code_coverage_check"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
SECONDS = 600
FAMILIES = "\nFAMILIES"
TESTS = "golden_run"
SUMMARY = "executable lines,"
MAX_SHOWN = 500
PASSED = "passed"
TOOL = "mutate"
EVERY = 10
FACTOR = 10
LEAST = 10
TIMED_OUT = "timed out after"
RULES = "rules"
RULE = "rule"
ROOT_OPTION = "--root"
ARC_END = 3
NOT_RUN = re.compile(r"(.+):(\d+): not run")
NOT_TAKEN = re.compile(r"(.+):(\d+) -> (-?\d+)")
TEST_MODULE = """import io
import unittest

from {package} import cli


class Samples(unittest.TestCase):
    def test_run(self):
        for arguments in {calls!r}:
            cli.main(arguments, out=io.StringIO(), err=io.StringIO())
"""


def _module_of(source: Path, flavour: common.Flavour, rule: str) -> Path:
    # The rule's module, relative to the root of the checkout.
    folder = source / flavour.folder / flavour.package / RULES
    marker = f'rule_id = "{rule}"'
    found = [path for path in sorted(folder.glob("*.py"))
             if marker in path.read_text(encoding=ENCODING)]
    if len(found) != 1:
        message = f"expected one module for {rule}, found {len(found)}"
        raise common.UsageError(message)
    return found[0].relative_to(source)


def _copy(
    source: Path, flavour: common.Flavour, rule: str, root: Path
) -> None:
    ignore = shutil.ignore_patterns("__pycache__")
    package = Path(flavour.folder) / flavour.package
    shutil.copytree(source / package, root / package, ignore=ignore)
    samples = golden.folder_of(source, flavour, rule)
    shutil.copytree(samples, golden.folder_of(root, flavour, rule))


def _breaks(
    module: Path, flavour: common.Flavour, rule: str
) -> dict[str, list[object]]:
    command = [flavour.interpreter, "-B", "-m", "tools.agent_tools.mutants",
               str(module), rule]
    done = common.run(command, REPOSITORY, SECONDS)
    if done.code != EXIT_OK:
        message = f"could not list the breaks: {done.output[:MAX_SHOWN]}"
        raise common.CannotRunError(message)
    return json.loads(done.output)


def _calls(
    flavour: common.Flavour, samples: Path, stage: Path
) -> list[list[str]]:
    # One run for the plain samples, one more for each sample that is
    # judged under a path of its own (paths.json).
    plain = []
    calls = []
    for item in golden.samples(samples, flavour):
        judged = golden_one.judged_path(samples, item)
        if judged is None:
            plain.append(str(item.path))
            continue
        base = stage / str(len(calls))
        (base / judged).parent.mkdir(parents=True)
        shutil.copyfile(item.path, base / judged)
        calls.append(["check", ROOT_OPTION, str(base), str(base / judged)])
    first = [["check", ROOT_OPTION, str(samples), *plain]] if plain else []
    return first + calls


def _trace(flavour: common.Flavour, rule: str, root: Path) -> str:
    folder = root / flavour.folder
    samples = golden.folder_of(root, flavour, rule)
    calls = _calls(flavour, samples, root / "staged")
    tests = folder / TESTS
    tests.mkdir()
    (tests / "__init__.py").write_text("", encoding=ENCODING)
    text = TEST_MODULE.format(package=flavour.package, calls=calls)
    (tests / "test_samples.py").write_text(text, encoding=ENCODING)
    command = ["env", f"PYTHONPATH={REPOSITORY / COVTRACE}",
               flavour.interpreter, "-B", "-m", "covtrace",
               "--package", flavour.package, "--tests", TESTS,
               ROOT_OPTION, str(folder)]
    done = common.run(command, folder, SECONDS)
    if SUMMARY not in done.output:
        message = f"covtrace gave no report: {done.output[-MAX_SHOWN:]}"
        raise common.CannotRunError(message)
    return done.output


def _unreached(
    output: str, module: str, definitions: list[list[int]]
) -> tuple[list[int], list[str]]:
    def ours(match: re.Match[str] | None) -> bool:
        return bool(match) and match[1] == module and any(
            first <= int(match[2]) <= last for first, last in definitions
        )

    lines: list[int] = []
    branches: list[str] = []
    for line in output.splitlines():
        missed = NOT_RUN.fullmatch(line)
        arc = NOT_TAKEN.fullmatch(line)
        if ours(missed):
            lines.append(int(missed[2]))
        elif ours(arc):
            branches.append(f"{arc[2]} -> {arc[ARC_END]}")
    return lines, branches


def _passes(
    flavour: common.Flavour, rule: str, root: Path, seconds: int = SECONDS
) -> tuple[bool, bool]:
    # Whether the samples all pass, and whether a run took too long.
    try:
        results = golden_one.results(root, flavour, rule, seconds)
    except common.CannotRunError as error:
        return False, str(error).startswith(TIMED_OUT)
    return all(result[PASSED] for result in results), False


def _limit(seconds: float) -> int:
    # Ten times the plain run of the samples, and at least ten seconds.
    return max(LEAST, int(seconds * FACTOR) + 1)


def _survivors(
    flavour: common.Flavour,
    rule: str,
    root: Path,
    mutants: list[dict[str, object]],
    seconds: int,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    path = root / _module_of(root, flavour, rule)
    source = path.read_bytes()
    found = []
    slow = []
    for number, item in enumerate(mutants, 1):
        if number % EVERY == 0:
            events.log(REPOSITORY, TOOL, events.PROGRESS, rule=rule,
                       mutant=number, of=len(mutants))
        after = item["after"].encode(ENCODING)
        path.write_bytes(
            source[:item["start"]] + after + source[item["end"]:]
        )
        passed, timed_out = _passes(flavour, rule, root, seconds)
        shown = {key: item[key] for key in ("line", "before", "after")}
        if passed:
            found.append(shown)
        if timed_out:
            slow.append(shown)
    path.write_bytes(source)
    return found, slow


def _examine(
    source: Path, flavour: common.Flavour, rule: str, root: Path
) -> dict[str, object]:
    module = _module_of(source, flavour, rule)
    _copy(source, flavour, rule, root)
    began = time.monotonic()
    passed, _ = _passes(flavour, rule, root)
    plain = time.monotonic() - began
    if not passed:
        message = (f"the samples of {rule} do not pass before anything "
                   "is broken: run golden_one first")
        raise common.CannotRunError(message)
    breaks = _breaks(root / module, flavour, rule)
    output = _trace(flavour, rule, root)
    shown = module.relative_to(flavour.folder).as_posix()
    lines, branches = _unreached(output, shown, breaks["definitions"])
    survivors, timeouts = _survivors(
        flavour, rule, root, breaks["mutants"], _limit(plain)
    )
    return {
        RULE: rule,
        "module": module.as_posix(),
        "lines_not_reached": lines,
        "branches_not_reached": branches,
        "breaks": len(breaks["mutants"]),
        "survivors": survivors,
        "timeouts": timeouts,
        PASSED: not (lines or branches or survivors),
    }


def _has_families(source: Path, flavour: common.Flavour) -> bool:
    path = source / flavour.folder / flavour.package / RULES / "registry.py"
    text = path.read_text(encoding=ENCODING) if path.is_file() else ""
    return FAMILIES in text


def _one(
    source: Path, flavour: common.Flavour, rule: str
) -> dict[str, object]:
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve()
        with events.timed(REPOSITORY, TOOL, rule=rule):
            return _examine(source, flavour, rule, copy)


def _reports(
    source: Path, flavour: common.Flavour, rules: list[str], jobs: int = 1
) -> list[dict[str, object]]:
    if not _has_families(source, flavour):
        message = ("mutate supports only a flavour whose registry lists "
                   "family modules, as Python's does")
        raise common.UsageError(message)
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        futures = [pool.submit(_one, source, flavour, rule)
                   for rule in rules]
        return [future.result() for future in futures]


def main(argv: Sequence[str] | None = None) -> int:
    """Examine the rules that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="mutate", description="Test whether samples notice a wrong rule."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument(RULES, nargs="+", metavar="RULE-ID")
    parser.add_argument(ROOT_OPTION, type=Path, default=ROOT, metavar="DIR")
    parser.add_argument("--jobs", type=int, default=1, metavar="N")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        reports = _reports(
            arguments.root.resolve(), flavours[arguments.flavour],
            arguments.rules, arguments.jobs,
        )
    except common.UsageError as error:
        print(f"mutate: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"mutate: {error}", file=sys.stderr)
        return EXIT_CANNOT
    passed = all(report[PASSED] for report in reports)
    sys.stdout.write(common.render({PASSED: passed, RULES: reports}))
    return EXIT_OK if passed else EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
