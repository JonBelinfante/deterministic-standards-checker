# python-kind: library
"""Leave out the gates that a change cannot affect (see gate.py).

A round after a fix needs the test and branch gates only if a file that
the tests or the coverage see has changed. The golden samples are judged
by the golden gate, and Markdown is judged by the docs gate, so a round
that changes only those does not need the suite run again.
"""

from __future__ import annotations

__all__ = ["changed", "from_branch", "skip_entry", "unchanged"]

from pathlib import Path

from tools.agent_tools import common

GIT_SECONDS = 60
NOT_CODE_SUFFIX = (".md",)
LEFT_OUT = ("test", "branch")
GATE = "gate"
RAN = "ran"
PASSED = "passed"
TESTS = "tests"


def changed(root: Path, since: str) -> list[str] | None:
    """List the files that differ from a commit.

    Args:
        root: The checkout.
        since: The commit to compare with.

    Returns:
        The changed and the new files, or nothing if git cannot say.
    """
    commands = (["git", "diff", "--name-only", since],
                ["git", "ls-files", "--others", "--exclude-standard"])
    found: list[str] = []
    for command in commands:
        try:
            done = common.run(command, root, GIT_SECONDS)
        except common.CannotRunError:
            return None
        if done.code != 0:
            return None
        found.extend(done.output.split())
    return found


def _is_code(folder: str, path: str) -> bool:
    # Whether a changed file can change what the tests or coverage see.
    sample = f"{folder}/testdata/"
    return not (path.startswith(sample) or path.endswith(NOT_CODE_SUFFIX))


def unchanged(root: Path, folder: str, since: str) -> list[str]:
    """Name the gates that a run since a commit leaves out.

    Args:
        root: The checkout.
        folder: The folder of the flavour, from the root.
        since: The commit to compare with.

    Returns:
        The test and branch gates if only samples and Markdown changed,
        else none. Git that cannot say gives none, so that a doubt
        runs every gate.
    """
    found = changed(root, since)
    if found is None or any(_is_code(folder, path) for path in found):
        return []
    return list(LEFT_OUT)


def skip_entry(name: str, since: str) -> dict[str, object]:
    """Write the report entry of a gate that was left out.

    Args:
        name: The gate.
        since: The commit the run compared with.

    Returns:
        An entry that passes and says why it was not run.
    """
    reason = f"no code changed since {since}"
    return {GATE: name, RAN: True, PASSED: True, "skipped": reason}


def from_branch(branch: dict[str, object]) -> dict[str, object]:
    """Read the test gate from the branch gate, which ran the tests.

    Args:
        branch: The report entry of the branch gate.

    Returns:
        The test gate's entry, with the result and the test count of
        the traced run.
    """
    return {GATE: "test", RAN: branch[RAN], PASSED: branch[PASSED],
            TESTS: branch.get(TESTS, 0), "via": "branch"}
