# python-kind: library
"""The text of a release: dates, CHANGELOG and release record."""

__all__ = [
    "CHANGELOG",
    "Release",
    "date_first_heading",
    "has_heading",
    "long_date",
    "record",
    "roll_changelog",
]

import datetime
from typing import NamedTuple

from tools.release_common import NEWLINE, ReleaseError

CHANGELOG = "CHANGELOG.md"
UNRELEASED = "## Unreleased"
HEADING = "## "
NOTHING = "Nothing yet."
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def long_date(iso: str) -> str:
    """Write a date in words.

    Args:
        iso: The date as `YYYY-MM-DD`.

    Returns:
        For example `1 December 2026`.
    """
    day = datetime.date.fromisoformat(iso)
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def headings(lines: list[str]) -> list[int]:
    """Find the lines that start a section.

    Args:
        lines: The lines of the CHANGELOG.

    Returns:
        The index of each heading line.
    """
    return [
        index for index, line in enumerate(lines) if line.startswith(HEADING)
    ]


def under(lines: list[str], start: int) -> str:
    """Take the text under one heading, up to the next.

    Args:
        lines: The lines of the CHANGELOG.
        start: The index of the heading.

    Returns:
        The text, without blank lines at either end.
    """
    later = [index for index in headings(lines) if index > start]
    end = later[0] if later else len(lines)
    return NEWLINE.join(lines[start + 1 : end]).strip(NEWLINE)


def has_heading(lines: list[str], version: str) -> bool:
    """Say whether a version has a heading.

    Args:
        lines: The lines of the CHANGELOG.
        version: The version.

    Returns:
        True when a heading is the version, or starts with it and a
        space.
    """
    own = f"{HEADING}{version}"
    return any(
        lines[index] == own or lines[index].startswith(own + " ")
        for index in headings(lines)
    )


def date_first_heading(text: str, new: str, iso: str) -> tuple[str, str]:
    """Date the heading of a first release.

    Args:
        text: The CHANGELOG.
        new: The version.
        iso: The date as `YYYY-MM-DD`.

    Returns:
        The new CHANGELOG and the text under the heading.

    Raises:
        ReleaseError: There is not exactly one heading in preparation.
    """
    lines = text.split(NEWLINE)
    start = f"{HEADING}{new} (in preparation"
    found = [
        index
        for index in headings(lines)
        if lines[index].startswith(start) and lines[index].endswith(")")
    ]
    if len(found) != 1:
        message = (
            f"{CHANGELOG} needs exactly one '{HEADING}{new} (in "
            "preparation ...)' heading for a first release"
        )
        raise ReleaseError(message)
    lines[found[0]] = f"{HEADING}{new} ({long_date(iso)})"
    return NEWLINE.join(lines), under(lines, found[0])


def unreleased_index(lines: list[str], new: str) -> int:
    """Find the one Unreleased heading.

    Args:
        lines: The lines of the CHANGELOG.
        new: The version that is about to be released.

    Returns:
        The index of the heading.

    Raises:
        ReleaseError: There is not exactly one, or the version has a
            heading.
    """
    found = [index for index in headings(lines) if lines[index] == UNRELEASED]
    if len(found) != 1:
        message = (
            f"{CHANGELOG} needs exactly one '{UNRELEASED}' "
            f"section, found {len(found)}"
        )
        raise ReleaseError(message)
    if has_heading(lines, new):
        message = f"{CHANGELOG} already has a heading for {new}"
        raise ReleaseError(message)
    return found[0]


def roll_changelog(text: str, new: str, iso: str) -> tuple[str, str]:
    """Turn the Unreleased section into the new release.

    Args:
        text: The CHANGELOG.
        new: The version.
        iso: The date as `YYYY-MM-DD`.

    Returns:
        The new CHANGELOG and the text that was under Unreleased.

    Raises:
        ReleaseError: There is nothing under Unreleased.
    """
    lines = text.split(NEWLINE)
    start = unreleased_index(lines, new)
    body = under(lines, start)
    if body in ("", NOTHING):
        message = f"{CHANGELOG} has nothing under '{UNRELEASED}'"
        raise ReleaseError(message)
    heading = [
        UNRELEASED,
        "",
        NOTHING,
        "",
        f"{HEADING}{new} ({long_date(iso)})",
    ]
    lines[start : start + 1] = heading
    return NEWLINE.join(lines), body


class Release(NamedTuple):
    """What a release record states.

    Attributes:
        version: The version.
        iso: The date as `YYYY-MM-DD`.
        previous: The previous tag, or an empty string.
        body: The text of the CHANGELOG for this release.
        numbers: The standard and constitution versions and the numbers
            of rules, clauses and tests.
        decisions: The notes added since the previous release.
    """

    version: str
    iso: str
    previous: str
    body: str
    numbers: dict[str, int]
    decisions: list[tuple[str, str]]


def summary(release: Release) -> list[str]:
    """Write the top of the release record.

    Args:
        release: What the record states.

    Returns:
        The lines.
    """
    numbers = release.numbers
    date = long_date(release.iso)
    return [
        f"# Release {release.version}",
        "",
        f"Date: {date}. Previous release: {release.previous or 'none'}.",
        "",
        f"Checker {release.version} · Java standard version "
        f"{numbers['standard']} · constitution version "
        f"{numbers['constitution']} · {numbers['rules']} rules · "
        f"{numbers['clauses']:,} clauses · {numbers['tests']:,} tests.",
        "",
    ]


def carries(version: str) -> list[str]:
    """Write what a release carries and how it is checked.

    Args:
        version: The version.

    Returns:
        The lines.
    """
    return [
        "## What the release carries",
        "",
        f"`javacheck.pyz` and `javacheck.pyz.sha256`, "
        f"`java-standard-plugin-{version}.tar.gz`, and the release "
        f"pack: `release-pack-{version}.md` (this record with the "
        "checksums, the commit, the tag and the machine that built it) "
        f"and `comfort-trail-{version}.json` (the verdict on the "
        "reference files). They are on the GitHub Release, not in git: "
        "the checksums depend on the build.",
        "",
        "## How it is checked",
        "",
        "`tools/release.py` runs the whole test pyramid "
        "(`make py-release`), builds the checker and the plugin, tags, "
        "and creates the Release. `java-release.yml` then rebuilds on "
        "a clean runner and checks that the checksum in the Release "
        "equals its own. See `docs/releasing.md`.",
        "",
    ]


def record(release: Release) -> str:
    """Write the release record that is kept in git.

    Args:
        release: What the record states.

    Returns:
        The text of `docs/releases/X.Y.Z.md`.
    """
    lines = summary(release) + [
        "## What changed (from the CHANGELOG)",
        "",
        release.body.strip(),
        "",
        f"## Decisions since {release.previous or 'the start'}",
        "",
    ]
    lines += [
        f"- [{title}](../decisions/{name})"
        for name, title in release.decisions
    ] or ["- None."]
    lines += [""] + carries(release.version)
    return NEWLINE.join(lines)
