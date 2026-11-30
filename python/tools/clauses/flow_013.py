# python-kind: library
"""The clauses of FLOW-013, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-013",
        0,
        "One `with` for two contexts is allowed.",
        "one_with",
        "a_with_in_a_with",
    ),
    (
        "FLOW-013",
        0,
        "A `with` that holds only a `with` fails.",
        "one_with",
        "a_with_in_a_with",
    ),
    (
        "FLOW-013",
        0,
        "Every outer `with` of three is reported.",
        "one_with",
        "every_outer_with_is_reported",
    ),
    (
        "FLOW-013",
        0,
        "An async `with` is judged.",
        "one_with",
        "an_async_with",
    ),
    (
        "FLOW-013",
        0,
        "A `with` and an async `with` fail.",
        "one_with",
        "a_mixed_with",
    ),
    (
        "FLOW-013",
        0,
        "A `with` with more to do is allowed.",
        "a_with_with_more_to_do",
        "a_with_in_a_with",
    ),
    (
        "FLOW-013",
        0,
        "A `with` in a loop in a `with` is allowed.",
        "a_with_in_a_loop",
        "a_with_in_a_with",
    ),
]
