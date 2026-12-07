#!/usr/bin/env python3
# python-kind: script
"""Cross-check the checker with Docker's own build checks.

Usage:
    python3 -B -m tools.docker_cross_check
    python3 -B -m tools.docker_cross_check --report

The first form runs `docker buildx build --check` over the sample
corpus and the reference Dockerfiles. It records which of Docker's
build checks fire on each file, and rewrites corpus/docker-check.json.
The second form reads that file and prints the comparison with the
rules of this checker that name the same defect (delivery plan P10-3;
test strategy section 7).

Run it by hand, on a machine that has Docker. It loads the metadata of
each base image from the registry, so it needs the network. Nothing is
built or run: `--check` only evaluates Docker's build checks. This tool
is not part of the checker, and the test suite never runs Docker. A
test only reads the recorded file.

Exit codes:
    0  the record was written, or the report was printed.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
CORPUS = "corpus"
COMFORT = "testdata/comfort"
RESULT = ROOT / CORPUS / "docker-check.json"
EXPECTED = ROOT / CORPUS / "expected.json"
SUFFIX = ".Dockerfile"
ENCODING = "utf-8"
NEWLINE = "\n"
WARNING = re.compile(r"^WARNING: (\w+) - ", re.MULTILINE)
EXIT_OK = 0
DOCKER_SECONDS = 600
BOTH = "both"
ONLY_DOCKER = "only_docker"
ONLY_OURS = "only_ours"
BASE_004 = "DKF-BASE-004"
WARNINGS = "warnings"
FILES = "files"

# Docker build check -> the rules of this checker that name the same
# defect (standard, rule texts).
SAME_DEFECT = {
    "ConsistentInstructionCasing": ["DKF-STRUCT-004"],
    "DuplicateStageName": ["DKF-STAGE-001"],
    "MultipleInstructionsDisallowed": ["DKF-CMD-003"],
    "JSONArgsRecommended": ["DKF-CMD-001"],
    "LegacyKeyValueFormat": ["DKF-ENV-001"],
    "SecretsUsedInArgOrEnv": ["DKF-SEC-001"],
    "InvalidDefaultArgInFrom": [BASE_004],
    "UndefinedArgInFrom": [BASE_004],
    "UndefinedVar": ["DKF-ENV-002"],
    "WorkdirRelativePath": ["DKF-MISC-001"],
}


def files() -> list[Path]:
    """List the Dockerfiles to check.

    Returns:
        The files of the corpus, then the reference files.
    """
    pattern = "*" + SUFFIX
    found = sorted((ROOT / CORPUS).rglob(pattern))
    return found + sorted((ROOT / COMFORT).glob(pattern))


def check(path: Path, context: str) -> dict[str, object]:
    """Run Docker's build checks on one file.

    Args:
        path: The Dockerfile.
        context: The folder to use as the build context.

    Returns:
        The exit code, the checks that warned and whether it failed.
    """
    done = subprocess.run(
        ["docker", "buildx", "build", "--check", "--progress=plain",
         "-f", str(path), context],
        capture_output=True, text=True, check=False,
        timeout=DOCKER_SECONDS)
    output = done.stdout + done.stderr
    return {"exit": done.returncode,
            WARNINGS: sorted(set(WARNING.findall(output))),
            "error": "ERROR:" in output}


def record() -> int:
    """Run Docker over every file and write the record.

    Returns:
        The exit code.
    """
    results: dict[str, dict[str, object]] = {}
    with tempfile.TemporaryDirectory() as context:
        for path in files():
            name = path.relative_to(ROOT).as_posix()
            results[name] = check(path, context)
            print(name, results[name]["exit"],
                  ",".join(results[name][WARNINGS]), flush=True)
    version = subprocess.run(
        ["docker", "buildx", "version"], capture_output=True, text=True,
        check=False, timeout=DOCKER_SECONDS).stdout.strip()
    text = json.dumps({"tool": version, FILES: results}, indent=2,
                      sort_keys=True)
    with RESULT.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(text + NEWLINE)
    return EXIT_OK


def expected_rules() -> dict[str, list[str]]:
    """Read the rules that each corpus file is expected to break.

    Returns:
        The rules, by file.
    """
    return json.loads(EXPECTED.read_text(encoding=ENCODING))


def agreement(docker_says: bool, we_say: bool) -> str:
    """Say who reported a defect.

    Args:
        docker_says: Whether Docker warned.
        we_say: Whether this checker reported it.

    Returns:
        `both`, `only_docker`, `only_ours`, or `none`.
    """
    if docker_says and we_say:
        return BOTH
    if docker_says:
        return ONLY_DOCKER
    return ONLY_OURS if we_say else "none"


def compare_one(docker_rule: str, ours: list[str],
                data: dict[str, object],
                expected: dict[str, list[str]]) -> dict[str, list[str]]:
    """Compare one Docker check with the rules that match it.

    Args:
        docker_rule: The name of the Docker check.
        ours: The rules of this checker that name the same defect.
        data: The recorded Docker results.
        expected: The rules that each corpus file is expected to break.

    Returns:
        The corpus files, by who reported the defect.
    """
    found: dict[str, list[str]] = {BOTH: [], ONLY_DOCKER: [], ONLY_OURS: []}
    for name, result in sorted(data[FILES].items()):
        key = name.removeprefix(CORPUS + "/")
        if key == name:
            continue
        broken = expected.get(key, [])
        kind = agreement(docker_rule in result[WARNINGS],
                         any(rule in broken for rule in ours))
        found.get(kind, []).append(key)
    return found


def compare(data: dict[str, object],
            expected: dict[str, list[str]]) -> dict[str, dict[str, object]]:
    """Compare every Docker check that has a counterpart rule.

    Args:
        data: The recorded Docker results.
        expected: The rules that each corpus file is expected to break.

    Returns:
        For each Docker check: the rules, and the files where both,
        only Docker or only this checker reported the defect.
    """
    return {
        docker_rule: {"ours": ours,
                      **compare_one(docker_rule, ours, data, expected)}
        for docker_rule, ours in SAME_DEFECT.items()
    }


def fired_checks(data: dict[str, object]) -> set[str]:
    """Find the Docker checks that warned on any file.

    Args:
        data: The recorded Docker results.

    Returns:
        The names of the checks.
    """
    fired: set[str] = set()
    for result in data[FILES].values():
        fired.update(result[WARNINGS])
    return fired


def print_report() -> int:
    """Print the comparison of the recorded results.

    Returns:
        The exit code.
    """
    data = json.loads(RESULT.read_text(encoding=ENCODING))
    report = compare(data, expected_rules())
    print(data["tool"])
    for docker_rule, found in report.items():
        print(f"\n{docker_rule} <-> {', '.join(found['ours'])}: "
              f"both {len(found[BOTH])}, only Docker "
              f"{len(found[ONLY_DOCKER])}, only this checker "
              f"{len(found[ONLY_OURS])}")
        for label in (ONLY_DOCKER, ONLY_OURS):
            for key in found[label]:
                print(f"   {label.replace('_', ' ')}: {key}")
    extra = sorted(fired_checks(data) - set(SAME_DEFECT))
    print("\nDocker checks with no counterpart rule that fired "
          "somewhere:", ", ".join(extra) or "none")
    return EXIT_OK


def main() -> int:
    """Record or report, as the command line asks.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="docker_cross_check")
    parser.add_argument("--report", action="store_true")
    arguments = parser.parse_args()
    return print_report() if arguments.report else record()


if __name__ == "__main__":
    sys.exit(main())
