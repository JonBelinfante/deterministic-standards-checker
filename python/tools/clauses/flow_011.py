# python-kind: library
"""The clauses of FLOW-011, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_011 = "FLOW-011"
JOINED_TESTS = "joined_tests"
AN_IF_IN_AN_IF = "an_if_in_an_if"

CLAUSES = [
    (
        FLOW_011,
        0,
        "Joined tests are allowed.",
        JOINED_TESTS,
        AN_IF_IN_AN_IF,
    ),
    (
        FLOW_011,
        0,
        "An `if` that holds only an `if` fails.",
        JOINED_TESTS,
        AN_IF_IN_AN_IF,
    ),
    (
        FLOW_011,
        0,
        "Each outer `if` of three levels is reported.",
        JOINED_TESTS,
        "three_levels",
    ),
    (
        FLOW_011,
        0,
        "An `if` in a loop is judged.",
        JOINED_TESTS,
        "an_if_in_a_loop",
    ),
    (
        FLOW_011,
        0,
        "An inner `if` with an `else` is allowed.",
        "an_inner_if_with_else",
        AN_IF_IN_AN_IF,
    ),
    (
        FLOW_011,
        0,
        "An outer `if` with an `else` is allowed.",
        "an_outer_if_with_else",
        AN_IF_IN_AN_IF,
    ),
    (
        FLOW_011,
        0,
        "More than one statement is allowed.",
        "more_than_one_statement",
        AN_IF_IN_AN_IF,
    ),
    (
        FLOW_011,
        0,
        "An `elif` is allowed.",
        "an_elif",
        AN_IF_IN_AN_IF,
    ),
]
