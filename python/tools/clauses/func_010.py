# python-kind: library
"""The clauses of FUNC-010, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-010",
        0,
        "A loop is allowed.",
        "a_loop",
        "a_dotted_call",
    ),
    (
        "FUNC-010",
        0,
        "`functools.reduce` fails.",
        "a_loop",
        "a_dotted_call",
    ),
    (
        "FUNC-010",
        0,
        "An imported `reduce` fails.",
        "a_loop",
        "an_imported_name",
    ),
    (
        "FUNC-010",
        0,
        "A call in a function fails.",
        "a_loop",
        "in_a_function",
    ),
    (
        "FUNC-010",
        0,
        "Each call is reported.",
        "a_loop",
        "two_calls",
    ),
    (
        "FUNC-010",
        0,
        "A method named `reduce` of another object is allowed.",
        "another_reduce",
        "a_dotted_call",
    ),
    (
        "FUNC-010",
        0,
        (
            "A function named `reduce` that is not imported is "
            "allowed."
        ),
        "a_reduce_that_is_not_imported",
        "an_imported_name",
    ),
    (
        "FUNC-010",
        0,
        "Other calls of `functools` are allowed.",
        "functools_other_calls",
        "a_dotted_call",
    ),
]
