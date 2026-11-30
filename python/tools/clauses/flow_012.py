# python-kind: library
"""The clauses of FLOW-012, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_012 = "FLOW-012"
RETURNING_THE_TEST = "returning_the_test"
TRUE_THEN_FALSE = "true_then_false"

CLAUSES = [
    (
        FLOW_012,
        0,
        "Returning the test is allowed.",
        RETURNING_THE_TEST,
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_012,
        0,
        "`if c: return True` then `return False` fails.",
        RETURNING_THE_TEST,
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_012,
        0,
        "`if c: return False` then `return True` fails.",
        RETURNING_THE_TEST,
        "false_then_true",
    ),
    (
        FLOW_012,
        0,
        "An `if` and `else` that return booleans fail.",
        RETURNING_THE_TEST,
        "an_if_else",
    ),
    (
        FLOW_012,
        0,
        "A pair inside a branch fails.",
        RETURNING_THE_TEST,
        "in_a_branch",
    ),
    (
        FLOW_012,
        0,
        "A pair in a method fails.",
        RETURNING_THE_TEST,
        "in_a_method",
    ),
    (
        FLOW_012,
        0,
        "Returns that are not booleans are allowed.",
        "returns_that_are_not_booleans",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_012,
        0,
        "The same boolean twice is allowed.",
        "the_same_boolean_twice",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_012,
        0,
        "A branch with more than a return is allowed.",
        "more_than_a_return",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_012,
        0,
        "A statement between the two returns is allowed.",
        "something_between",
        TRUE_THEN_FALSE,
    ),
    (
        FLOW_012,
        0,
        "An `else` with more than a return is allowed.",
        "an_else_with_more",
        "an_if_else",
    ),
]
