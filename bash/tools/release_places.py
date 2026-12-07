# python-kind: library
"""Every place that states the Bash checker's version."""

from __future__ import annotations

__all__ = ["PLACES", "README_PLACES", "VERSION_FILE"]

import re

VERSION_FILE = "bash/bashcheck/version.py"
README = "README.md"
DESIGN = "bash/docs/design/bash-checker-solution-design.md"

IN_PACKAGE = re.compile(r"""
    (?P<head>VERSION\ =\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)
IN_PLUGIN = re.compile(r"""
    (?P<head>"version":\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)
IN_LINE = re.compile(r"""
    (?P<head>bash-check\ )
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>\ \|)
""", re.VERBOSE)
IN_LATEST = re.compile(r"""
    (?P<head>\|\ Latest\ release\ \|\ `v)
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>`)
""", re.VERBOSE)
IN_INSTRUCTIONS = re.compile(r"""
    (?P<head>Version\ )
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>,\ Bash\ standard\ version)
""", re.VERBOSE)
IN_INTRODUCTION = re.compile(r"""
    ^(?P<head>Version\ )
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>\ ·)
""", re.VERBOSE | re.MULTILINE)
IN_SNAPSHOT = re.compile(r"""
    (?P<head>"checkerVersion":\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)
IN_COMPACT = re.compile(r"""
    (?P<head>"checkerVersion":")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)
IN_TABLE = re.compile(r"""
    (?P<head>\|\ Bash\ \|\ `v)
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>`\ \()
    (?P<date>\d+\ \w+\ \d{4})
    (?P<end>\))
""", re.VERBOSE)

# Every place that states the current version: the file, a pattern whose
# group `version` is the version, and how many matches there must be.
# A statement about a past release does not belong here.
PLACES: tuple[tuple[str, re.Pattern[str], int], ...] = (
    (VERSION_FILE, IN_PACKAGE, 1),
    ("bash/plugin/.claude-plugin/plugin.json", IN_PLUGIN, 1),
    (README, IN_LINE, 1),
    (README, IN_LATEST, 1),
    ("CLAUDE.md", IN_INSTRUCTIONS, 1),
    ("bash/README.md", IN_INTRODUCTION, 1),
    (DESIGN, IN_LINE, 1),
    (DESIGN, IN_SNAPSHOT, 1),
    (DESIGN, IN_COMPACT, 1),
)
# The release table of the root README also states the date, in the
# group `date`.
README_PLACES: tuple[tuple[str, re.Pattern[str], int], ...] = (
    (README, IN_TABLE, 1),
)
