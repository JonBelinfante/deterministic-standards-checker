# python-kind: library
"""The clauses of FLOW-015, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_015 = "FLOW-015"
ZIP_WITH_STRICT = "zip_with_strict"
ZIP_WITH_NO_STRICT = "zip_with_no_strict"

CLAUSES = [
    (
        FLOW_015,
        0,
        "A `zip` with `strict=` is allowed.",
        ZIP_WITH_STRICT,
        ZIP_WITH_NO_STRICT,
    ),
    (
        FLOW_015,
        0,
        "A `zip` with no `strict=` fails.",
        ZIP_WITH_STRICT,
        ZIP_WITH_NO_STRICT,
    ),
    (
        FLOW_015,
        0,
        "A `zip` of one iterable fails.",
        ZIP_WITH_STRICT,
        "zip_with_one_argument",
    ),
    (
        FLOW_015,
        0,
        "A `zip` in a loop fails.",
        ZIP_WITH_STRICT,
        "zip_in_a_loop",
    ),
    (
        FLOW_015,
        0,
        "Another keyword is not `strict=`.",
        ZIP_WITH_STRICT,
        "zip_with_other_keywords",
    ),
    (
        FLOW_015,
        0,
        "Each call is judged.",
        ZIP_WITH_STRICT,
        "two_calls",
    ),
    (
        FLOW_015,
        0,
        "A function that is not `zip` is allowed.",
        "another_function",
        ZIP_WITH_NO_STRICT,
    ),
]
