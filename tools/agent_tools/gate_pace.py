# python-kind: library
"""Say how long a gate took, whether that is usual, and what is slow.

A gate result gets its seconds. When the same gate of the same
flavour took more than one and a half times its usual time (the median
of its earlier passing runs in the event history), the result says so,
so that a slowdown is seen on the run that causes it and not months
later. The branch gate also lists its ten slowest test classes, from
the lines that the coverage tool prints.
"""

from __future__ import annotations

__all__ = ["FACTOR", "LEAST_RUNS", "SLOWEST", "note", "slowest", "usual"]

from pathlib import Path
import re
import statistics

from tools.agent_tools import events

FACTOR = 1.5
LEAST_RUNS = 3
SLOWEST = 10
GATE = "gate"
FOLDER = "folder"
SECONDS = "seconds"
CLASS_LINE = re.compile(r"\] (\S+): (\d+) tests?, ([0-9.]+)s", re.MULTILINE)


def _passed(record: dict[str, object], name: str, folder: str) -> bool:
    # Whether the record is the end of a passing run of this gate.
    return (
        record.get("tool") == GATE and record.get("event") == events.END
        and record.get(GATE) == name and record.get(FOLDER) == folder
        and bool(record.get("ok")) and SECONDS in record
    )


def usual(root: Path, name: str, folder: str) -> float:
    """Find the usual seconds of a gate.

    Args:
        root: Any checkout of the repository.
        name: The gate.
        folder: The flavour's folder.

    Returns:
        The median seconds of its earlier runs that passed, or 0 when
        there are fewer than `LEAST_RUNS`.
    """
    seconds = [
        float(str(record[SECONDS]))
        for record in events.read_history(root)
        if _passed(record, name, folder)
    ]
    if len(seconds) < LEAST_RUNS:
        return 0.0
    return statistics.median(seconds)


def note(took: float, median: float) -> str:
    """Say whether a run was slower than usual.

    Args:
        took: The seconds of this run.
        median: The usual seconds, or 0 if not known.

    Returns:
        A sentence when the run took more than `FACTOR` times the
        usual, and nothing otherwise.
    """
    if median and took > FACTOR * median:
        return (f"{took:.0f} s is {took / median:.1f} times the usual "
                f"{median:.0f} s")
    return ""


def slowest(output: str) -> list[dict[str, object]]:
    """List the slowest test classes of a coverage run.

    Args:
        output: What the coverage tool printed.

    Returns:
        Up to `SLOWEST` entries with the class and its seconds, longest
        first.
    """
    found = [
        {"class": name, "tests": int(count), SECONDS: float(seconds)}
        for name, count, seconds in CLASS_LINE.findall(output)
    ]
    found.sort(key=lambda item: (-float(str(item[SECONDS])),
                                 str(item["class"])))
    return found[:SLOWEST]
