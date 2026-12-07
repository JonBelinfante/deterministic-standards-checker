# python-kind: library
"""The clauses of IO-003, one for each statement."""

__all__ = ["CLAUSES"]

IO_003 = "IO-003"
CHECK_AND_TIMEOUT = "check_and_timeout"
NEITHER = "neither"

CLAUSES = [
    (
        IO_003,
        0,
        "A call with both is allowed.",
        CHECK_AND_TIMEOUT,
        NEITHER,
    ),
    (
        IO_003,
        0,
        "Keywords that are passed on are allowed.",
        "hidden_keywords",
        NEITHER,
    ),
    (
        IO_003,
        0,
        "Another `subprocess` function is allowed.",
        "another_function",
        NEITHER,
    ),
    (
        IO_003,
        0,
        "A `run` of another name is allowed.",
        "another_run",
        NEITHER,
    ),
    (
        IO_003,
        0,
        "A call with neither fails.",
        CHECK_AND_TIMEOUT,
        NEITHER,
    ),
    (
        IO_003,
        0,
        "A call with no timeout fails.",
        CHECK_AND_TIMEOUT,
        "no_timeout",
    ),
    (
        IO_003,
        0,
        "A call with no check fails.",
        CHECK_AND_TIMEOUT,
        "no_check",
    ),
    (
        IO_003,
        0,
        "An imported `run` fails.",
        CHECK_AND_TIMEOUT,
        "an_imported_run",
    ),
    (
        IO_003,
        0,
        "An alias of `subprocess` fails.",
        CHECK_AND_TIMEOUT,
        "an_alias",
    ),
]
