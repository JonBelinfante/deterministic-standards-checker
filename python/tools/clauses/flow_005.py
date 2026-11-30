# python-kind: library
"""The clauses of FLOW-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-005",
        0,
        "A `match` ends with `case _:`.",
        "a_match_with_a_wildcard",
        "no_wildcard",
    ),
    (
        "FLOW-005",
        0,
        "A wildcard that is not last fails.",
        "a_match_with_a_wildcard",
        "a_wildcard_that_is_not_last",
    ),
    (
        "FLOW-005",
        0,
        "A capture is not a wildcard.",
        "a_match_with_a_wildcard",
        "a_capture_is_not_a_wildcard",
    ),
    (
        "FLOW-005",
        0,
        "A wildcard with a guard is not a wildcard.",
        "a_match_with_a_wildcard",
        "a_wildcard_with_a_guard",
    ),
    (
        "FLOW-005",
        0,
        "A nested `match` is judged on its own.",
        "a_match_with_a_wildcard",
        "a_nested_match",
    ),
    (
        "FLOW-005",
        0,
        "A `match` of only a wildcard is allowed.",
        "only_a_wildcard",
        "no_wildcard",
    ),
    (
        "FLOW-005",
        0,
        "A file with no `match` is allowed.",
        "no_match",
        "no_wildcard",
    ),
]
