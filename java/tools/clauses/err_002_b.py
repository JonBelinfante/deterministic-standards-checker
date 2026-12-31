# python-kind: library
"""The clauses of ERR-002, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `err_002.py`. This part holds the clauses on a
`try` whose body is only one call of `close()` with no arguments, with
or without a receiver: a `catch` of it is not judged. The exemption of
ERR-001 for a `try` with a resource header is not copied.
"""

__all__ = ["CLAUSES"]

ERR_002 = "ERR-002"
CLOSE_ONLY_TRY = "close_only_try"

CLAUSES = [
    (
        ERR_002,
        0,
        (
            "A `catch` of `Exception` or `Throwable` of a `try` whose body "
            "is only one call of `close()` is not judged; one of a `try` "
            "body of another call is."
        ),
        CLOSE_ONLY_TRY,
        "catches_exception",
    ),
    (
        ERR_002,
        0,
        (
            "An unqualified `close()` as the only statement of the `try` "
            "is exempt; `close()` and another statement are not."
        ),
        "close_unqualified",
        "close_with_other_statement",
    ),
    (
        ERR_002,
        0,
        "A `try` body of two calls of `close()` is not exempt.",
        CLOSE_ONLY_TRY,
        "two_close_calls",
    ),
    (
        ERR_002,
        0,
        "A call of `close` with an argument is not `close()`: not exempt.",
        CLOSE_ONLY_TRY,
        "close_with_argument",
    ),
    (
        ERR_002,
        0,
        (
            "A `close()` inside an `if` is not the whole body of the "
            "`try`, and is not exempt."
        ),
        CLOSE_ONLY_TRY,
        "close_in_if",
    ),
    (
        ERR_002,
        0,
        (
            "A `try` with a resource header is not exempt for the header, "
            "unlike in ERR-001."
        ),
        CLOSE_ONLY_TRY,
        "try_with_resources",
    ),
    (
        ERR_002,
        0,
        (
            "The `close()` is the body of the `try`: one in the body of "
            "the `catch` does not exempt the clause."
        ),
        CLOSE_ONLY_TRY,
        "close_in_catch_body",
    ),
]
