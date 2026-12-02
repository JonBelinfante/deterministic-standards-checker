# python-kind: library
"""Every place that states the Dockerfile checker's version."""

from __future__ import annotations

__all__ = ["PLACES", "README_PLACES", "VERSION_FILE"]

import re

VERSION_FILE = "dockerfilecheck/version.py"
README = "../README.md"

IN_PACKAGE = re.compile(r"""
    (?P<head>__version__\ =\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)
IN_PLUGIN = re.compile(r"""
    (?P<head>"version":\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)
IN_SNAPSHOT = re.compile(r"""
    (?P<head>"checkerVersion":\ ")
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>")
""", re.VERBOSE)

IN_TAG = re.compile(r"""
    (?P<head>`dockerfile-v)
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>`\ \(Dockerfile\ standard\ version)
""", re.VERBOSE)
IN_PACKAGE_LINE = re.compile(r"""
    (?P<head>dockerfilecheck\ )
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>;\ constitution)
""", re.VERBOSE)
IN_TABLE = re.compile(r"""
    (?P<head>\|\ Dockerfile\ \|\ `dockerfile-v)
    (?P<version>\d+\.\d+\.\d+)
    (?P<tail>`\ \()
    (?P<date>\d+\ \w+\ \d{4})
    (?P<end>\))
""", re.VERBOSE)

# Every place that states the current version: the file, a pattern whose
# group `version` is the version, and how many matches there must be.
PLACES: tuple[tuple[str, re.Pattern[str], int], ...] = (
    (VERSION_FILE, IN_PACKAGE, 1),
    ("plugin/.claude-plugin/plugin.json", IN_PLUGIN, 1),
    ("testdata/comfort/expected.json", IN_SNAPSHOT, 1),
)
# What the root README says about this flavour. It sits outside this
# folder. The release table also states the date, in the group `date`.
README_PLACES: tuple[tuple[str, re.Pattern[str], int], ...] = (
    (README, IN_TAG, 1),
    (README, IN_PACKAGE_LINE, 1),
    (README, IN_TABLE, 1),
)
