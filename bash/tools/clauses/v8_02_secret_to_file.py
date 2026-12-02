# python-kind: library
"""Clauses for SEC-008, a secret written to a file.

Version 8 clauses for SEC-008 (Bash decision 025): a secret is not
written to a file before `umask 077`.
"""

__all__ = ["CLAUSES"]

SEC_008 = "SEC-008"
AFTER_UMASK = "after-umask"
NO_UMASK = "no-umask"

CLAUSES = [
    (
        SEC_008, 0,
        "A secret written to a file after `umask 077` is accepted.",
        AFTER_UMASK,
        NO_UMASK,
    ),
    (
        SEC_008, 0,
        "A secret written to a file with no earlier `umask` is reported.",
        AFTER_UMASK,
        NO_UMASK,
    ),
    (
        SEC_008, 0,
        "An `umask` that comes later does not count.",
        AFTER_UMASK,
        "umask-after",
    ),
    (
        SEC_008, 0,
        "A mask that leaves group or other bits open does not count.",
        AFTER_UMASK,
        "weak-umask",
    ),
    (
        SEC_008, 0,
        "A name that is not secret-like is not covered.",
        "no-secret",
        NO_UMASK,
    ),
    (
        SEC_008, 0,
        "A name ending `_file`, `_path` or `_dir` is a location and is not "
        "covered.",
        "location-name",
        NO_UMASK,
    ),
    (
        SEC_008, 0,
        "A command that writes no file (a pipe) is not covered.",
        "not-a-file",
        NO_UMASK,
    ),
    (
        SEC_008, 0,
        "The length `${#name}` is not the secret.",
        "length-only",
        NO_UMASK,
    ),
]
