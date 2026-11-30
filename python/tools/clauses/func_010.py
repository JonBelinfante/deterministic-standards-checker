# python-kind: library
"""The clauses of FUNC-010, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_010 = "FUNC-010"
A_LOOP = "a_loop"
A_DOTTED_CALL = "a_dotted_call"

CLAUSES = [
    (
        FUNC_010,
        0,
        "A loop is allowed.",
        A_LOOP,
        A_DOTTED_CALL,
    ),
    (
        FUNC_010,
        0,
        "`functools.reduce` fails.",
        A_LOOP,
        A_DOTTED_CALL,
    ),
    (
        FUNC_010,
        0,
        "An imported `reduce` fails.",
        A_LOOP,
        "an_imported_name",
    ),
    (
        FUNC_010,
        0,
        "A call in a function fails.",
        A_LOOP,
        "in_a_function",
    ),
    (
        FUNC_010,
        0,
        "Each call is reported.",
        A_LOOP,
        "two_calls",
    ),
    (
        FUNC_010,
        0,
        "A method named `reduce` of another object is allowed.",
        "another_reduce",
        A_DOTTED_CALL,
    ),
    (
        FUNC_010,
        0,
        (
            "A function named `reduce` that is not imported is "
            "allowed."
        ),
        "a_reduce_that_is_not_imported",
        "an_imported_name",
    ),
    (
        FUNC_010,
        0,
        "Other calls of `functools` are allowed.",
        "functools_other_calls",
        A_DOTTED_CALL,
    ),
]
