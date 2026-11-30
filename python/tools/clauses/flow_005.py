# python-kind: library
"""The clauses of FLOW-005, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_005 = "FLOW-005"
A_MATCH_WITH_A_WILDCARD = "a_match_with_a_wildcard"
NO_WILDCARD = "no_wildcard"

CLAUSES = [
    (
        FLOW_005,
        0,
        "A `match` ends with `case _:`.",
        A_MATCH_WITH_A_WILDCARD,
        NO_WILDCARD,
    ),
    (
        FLOW_005,
        0,
        "A wildcard that is not last fails.",
        A_MATCH_WITH_A_WILDCARD,
        "a_wildcard_that_is_not_last",
    ),
    (
        FLOW_005,
        0,
        "A capture is not a wildcard.",
        A_MATCH_WITH_A_WILDCARD,
        "a_capture_is_not_a_wildcard",
    ),
    (
        FLOW_005,
        0,
        "A wildcard with a guard is not a wildcard.",
        A_MATCH_WITH_A_WILDCARD,
        "a_wildcard_with_a_guard",
    ),
    (
        FLOW_005,
        0,
        "A nested `match` is judged on its own.",
        A_MATCH_WITH_A_WILDCARD,
        "a_nested_match",
    ),
    (
        FLOW_005,
        0,
        "A `match` of only a wildcard is allowed.",
        "only_a_wildcard",
        NO_WILDCARD,
    ),
    (
        FLOW_005,
        0,
        "A file with no `match` is allowed.",
        "no_match",
        NO_WILDCARD,
    ),
]
