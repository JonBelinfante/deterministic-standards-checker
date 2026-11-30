# python-kind: library
"""The clauses of FLOW-011, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-011",
        0,
        "Joined tests are allowed.",
        "joined_tests",
        "an_if_in_an_if",
    ),
    (
        "FLOW-011",
        0,
        "An `if` that holds only an `if` fails.",
        "joined_tests",
        "an_if_in_an_if",
    ),
    (
        "FLOW-011",
        0,
        "Each outer `if` of three levels is reported.",
        "joined_tests",
        "three_levels",
    ),
    (
        "FLOW-011",
        0,
        "An `if` in a loop is judged.",
        "joined_tests",
        "an_if_in_a_loop",
    ),
    (
        "FLOW-011",
        0,
        "An inner `if` with an `else` is allowed.",
        "an_inner_if_with_else",
        "an_if_in_an_if",
    ),
    (
        "FLOW-011",
        0,
        "An outer `if` with an `else` is allowed.",
        "an_outer_if_with_else",
        "an_if_in_an_if",
    ),
    (
        "FLOW-011",
        0,
        "More than one statement is allowed.",
        "more_than_one_statement",
        "an_if_in_an_if",
    ),
    (
        "FLOW-011",
        0,
        "An `elif` is allowed.",
        "an_elif",
        "an_if_in_an_if",
    ),
]
