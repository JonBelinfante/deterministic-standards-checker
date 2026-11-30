# python-kind: library
"""The clauses of FLOW-015, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-015",
        0,
        "A `zip` with `strict=` is allowed.",
        "zip_with_strict",
        "zip_with_no_strict",
    ),
    (
        "FLOW-015",
        0,
        "A `zip` with no `strict=` fails.",
        "zip_with_strict",
        "zip_with_no_strict",
    ),
    (
        "FLOW-015",
        0,
        "A `zip` of one iterable fails.",
        "zip_with_strict",
        "zip_with_one_argument",
    ),
    (
        "FLOW-015",
        0,
        "A `zip` in a loop fails.",
        "zip_with_strict",
        "zip_in_a_loop",
    ),
    (
        "FLOW-015",
        0,
        "Another keyword is not `strict=`.",
        "zip_with_strict",
        "zip_with_other_keywords",
    ),
    (
        "FLOW-015",
        0,
        "Each call is judged.",
        "zip_with_strict",
        "two_calls",
    ),
    (
        "FLOW-015",
        0,
        "A function that is not `zip` is allowed.",
        "another_function",
        "zip_with_no_strict",
    ),
]
