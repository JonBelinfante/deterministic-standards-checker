#!/usr/bin/env python3
# python-kind: script
"""Run one rule's golden samples and show how each differs.

Usage:
    python3 -B -m tools.agent_tools.golden_one FLAVOUR RULE-ID
        [--root DIR]

With --root, the checker and samples of another checkout are used, such
as an agent's worktree.

The flavour's checker is run as a separate process on the rule's samples
and only that rule's findings are compared. Where the flavour records
positions, a sample passes when its findings are at the recorded lines
and columns. Otherwise it passes when the rule fires on a failing sample
and stays silent on a passing one.

Exit codes:
    0  every sample gave its recorded result.
    1  at least one sample did not.
    2  an unknown flavour or rule, or a rule with no samples.
    3  the checker could not give an answer.
"""

from __future__ import annotations

__all__ = ["main", "results"]

import argparse
from collections import Counter
from collections.abc import Sequence
import json
from pathlib import Path
import shutil
import sys
import tempfile

from tools.agent_tools import common, golden

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
ANSWERED = (0, 1)
SECONDS = 600
MAX_SHOWN = 500
FAIL = "fail"
SAMPLE = "sample"
RULE = "rule"
PASSED = "passed"
ENV_SUFFIX = ".env"
PATHS = "paths.json"


def _tier_limited(root: Path, flavour: common.Flavour, rule: str) -> bool:
    path = root / flavour.folder / flavour.package / "data" / "rules.json"
    rules = json.loads(path.read_text(encoding=ENCODING))["rules"]
    entries = [entry for entry in rules if entry["id"] == rule]
    if not entries:
        message = f"{rule} is not in the flavour's rules.json"
        raise common.UsageError(message)
    return entries[0].get("tiers", "all") != "all"


def judged_path(folder: Path, sample: golden.Sample) -> str | None:
    """Give the path a sample is judged under, when paths.json has one.

    Args:
        folder: The rule's golden folder.
        sample: The sample.

    Returns:
        The path, or None when the sample is judged under its own.
    """
    # The path a sample is judged under, when paths.json gives one.
    listing = folder / PATHS
    if not listing.is_file():
        return None
    found = json.loads(listing.read_text(encoding=ENCODING))
    return found.get(sample.path.stem)


def _groups(
    folder: Path, found: list[golden.Sample]
) -> list[list[golden.Sample]]:
    # A sample with an env file beside it, or with a path of its own,
    # needs a run of its own.
    def alone(item: golden.Sample) -> bool:
        listed = judged_path(folder, item) is not None
        return _env_of(item).is_file() or listed

    plain = [item for item in found if not alone(item)]
    single = [[item] for item in found if alone(item)]
    return ([plain] if plain else []) + single


def _env_of(sample: golden.Sample) -> Path:
    return sample.path.with_suffix(ENV_SUFFIX)


def _command(
    flavour: common.Flavour, folder: Path, group: list[golden.Sample]
) -> list[str]:
    command = [flavour.interpreter, "-B", "-m", flavour.package, "check",
               "--root", str(folder), "--format", "json"]
    env = _env_of(group[0])
    if env.is_file():
        command += ["--env-file", str(env)]
    return command + [str(item.path) for item in group]


def _run(
    root: Path,
    flavour: common.Flavour,
    folder: Path,
    group: list[golden.Sample],
    rule: str,
    *,
    seconds: int,
) -> dict[str, list[str]]:
    command = _command(flavour, folder, group)
    done = common.run(command, root / flavour.folder, seconds)
    if done.code not in ANSWERED:
        text = done.output.replace(f"{root}/", "").strip()[:MAX_SHOWN]
        message = f"the checker gave no verdict (exit {done.code}): {text}"
        raise common.CannotRunError(message)
    try:
        files = json.loads(done.output)["files"]
    except ValueError as error:
        text = done.output.replace(f"{root}/", "").strip()[-MAX_SHOWN:]
        message = f"the checker gave no report (exit {done.code}): {text}"
        raise common.CannotRunError(message) from error
    found = {}
    for file in files:
        places = [item["location"] for item in file["findings"]
                  if item[RULE] == rule]
        found[file["path"]] = [
            f"{place['line']}:{place['column']}" for place in places
        ]
    return found


def _positions(
    root: Path,
    flavour: common.Flavour,
    group: list[golden.Sample],
    rule: str,
    *,
    seconds: int,
) -> dict[str, list[str]]:
    folder = golden.folder_of(root, flavour, rule)
    judged = judged_path(folder, group[0]) if len(group) == 1 else None
    if judged is None:
        return _run(root, flavour, folder, group, rule, seconds=seconds)
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary).resolve()
        target = base / judged
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(group[0].path, target)
        staged = golden.Sample(group[0].kind, target)
        found = _run(root, flavour, base, [staged], rule, seconds=seconds)
    return {group[0].name: found.get(judged, [])}


def _compare(
    sample: golden.Sample, got: list[str], *, positions: bool
) -> dict[str, object]:
    if not positions:
        return {SAMPLE: sample.name, "fired": bool(got),
                PASSED: bool(got) == (sample.kind == FAIL)}
    path = sample.path.with_suffix(".expected")
    if not path.is_file():
        return {SAMPLE: sample.name, PASSED: False,
                "problem": "no .expected file"}
    want = path.read_text(encoding=ENCODING).split()
    missing = Counter(want) - Counter(got)
    extra = Counter(got) - Counter(want)
    return {SAMPLE: sample.name, PASSED: got == want,
            "missing": sorted(missing.elements()),
            "unexpected": sorted(extra.elements())}


def results(
    root: Path, flavour: common.Flavour, rule: str,
    seconds: int = SECONDS,
) -> list[dict[str, object]]:
    """Run one rule's golden samples in a checkout of the repository.

    Args:
        root: The root of the checkout.
        flavour: The flavour of the rule.
        rule: The full rule identifier.
        seconds: How long one run of the checker may take.

    Returns:
        For each sample, whether it gave its recorded result and how it
        differed.

    Raises:
        UsageError: The rule is unknown or has no samples.
        CannotRunError: The checker gave no verdict.
    """
    folder = golden.folder_of(root, flavour, rule)
    found = golden.samples(folder, flavour)
    if not found:
        message = f"{rule} has no golden samples"
        raise common.UsageError(message)
    if _tier_limited(root, flavour, rule):
        message = (f"{rule} is limited to some script sizes, which "
                   "fragments cannot show: use the flavour's own tests")
        raise common.CannotRunError(message)
    got: dict[str, list[str]] = {}
    for group in _groups(folder, found):
        got.update(_positions(root, flavour, group, rule, seconds=seconds))
    return [
        _compare(item, got.get(item.name, []), positions=flavour.positions)
        for item in found
    ]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the samples of the rule that the command line names.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    parser = argparse.ArgumentParser(
        prog="golden_one", description="Run one rule's golden samples."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument(RULE, metavar="RULE-ID")
    parser.add_argument("--root", type=Path, default=ROOT, metavar="DIR")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        found = results(
            arguments.root.resolve(), flavours[arguments.flavour],
            arguments.rule,
        )
    except common.UsageError as error:
        print(f"golden_one: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"golden_one: {error}", file=sys.stderr)
        return EXIT_CANNOT
    passed = all(result[PASSED] for result in found)
    report = {RULE: arguments.rule, PASSED: passed, "samples": found}
    sys.stdout.write(common.render(report))
    return EXIT_OK if passed else EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
