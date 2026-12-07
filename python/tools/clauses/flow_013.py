# python-kind: library
"""The clauses of FLOW-013, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_013 = "FLOW-013"
ONE_WITH = "one_with"
A_WITH_IN_A_WITH = "a_with_in_a_with"

CLAUSES = [
    (
        FLOW_013,
        0,
        "One `with` for two contexts is allowed.",
        ONE_WITH,
        A_WITH_IN_A_WITH,
    ),
    (
        FLOW_013,
        0,
        "A `with` that holds only a `with` fails.",
        ONE_WITH,
        A_WITH_IN_A_WITH,
    ),
    (
        FLOW_013,
        0,
        "Every outer `with` of three is reported.",
        ONE_WITH,
        "every_outer_with_is_reported",
    ),
    (
        FLOW_013,
        0,
        "An async `with` is judged.",
        ONE_WITH,
        "an_async_with",
    ),
    (
        FLOW_013,
        0,
        "A `with` and an async `with` fail.",
        ONE_WITH,
        "a_mixed_with",
    ),
    (
        FLOW_013,
        0,
        "A `with` with more to do is allowed.",
        "a_with_with_more_to_do",
        A_WITH_IN_A_WITH,
    ),
    (
        FLOW_013,
        0,
        "A `with` in a loop in a `with` is allowed.",
        "a_with_in_a_loop",
        A_WITH_IN_A_WITH,
    ),
]
