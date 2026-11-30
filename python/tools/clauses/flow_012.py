# python-kind: library
"""The clauses of FLOW-012, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-012",
        0,
        "Returning the test is allowed.",
        "returning_the_test",
        "true_then_false",
    ),
    (
        "FLOW-012",
        0,
        "`if c: return True` then `return False` fails.",
        "returning_the_test",
        "true_then_false",
    ),
    (
        "FLOW-012",
        0,
        "`if c: return False` then `return True` fails.",
        "returning_the_test",
        "false_then_true",
    ),
    (
        "FLOW-012",
        0,
        "An `if` and `else` that return booleans fail.",
        "returning_the_test",
        "an_if_else",
    ),
    (
        "FLOW-012",
        0,
        "A pair inside a branch fails.",
        "returning_the_test",
        "in_a_branch",
    ),
    (
        "FLOW-012",
        0,
        "A pair in a method fails.",
        "returning_the_test",
        "in_a_method",
    ),
    (
        "FLOW-012",
        0,
        "Returns that are not booleans are allowed.",
        "returns_that_are_not_booleans",
        "true_then_false",
    ),
    (
        "FLOW-012",
        0,
        "The same boolean twice is allowed.",
        "the_same_boolean_twice",
        "true_then_false",
    ),
    (
        "FLOW-012",
        0,
        "A branch with more than a return is allowed.",
        "more_than_a_return",
        "true_then_false",
    ),
    (
        "FLOW-012",
        0,
        "A statement between the two returns is allowed.",
        "something_between",
        "true_then_false",
    ),
    (
        "FLOW-012",
        0,
        "An `else` with more than a return is allowed.",
        "an_else_with_more",
        "an_if_else",
    ),
]
