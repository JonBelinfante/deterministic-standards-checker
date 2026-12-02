# python-kind: library
"""Clauses for the names that end in `_file`, `_path` or `_dir`.

Version 8 clauses (kept in a v2_ file: these rules were rewritten for
version 2) (Bash decision 025): a name ending in `_file`, `_path` or
`_dir` is a location, not a secret.
"""

__all__ = ["CLAUSES"]

LOCATION_NAMES = "location-names"

CLAUSES = [
    (
        "CFG-001", 0,
        "A literal assigned to a name ending in `_file`, `_path` or `_dir` "
        "is a location and is accepted.",
        LOCATION_NAMES,
        "literal-password",
    ),
    (
        "OBS-007", 0,
        "A log message may expand a name ending in `_file`, `_path` or "
        "`_dir`.",
        LOCATION_NAMES,
        "secret-in-log",
    ),
    (
        "SEC-005", 0,
        "A name ending in `_file`, `_path` or `_dir` may be an argument of "
        "an external command.",
        LOCATION_NAMES,
        "plain-argument",
    ),
]
