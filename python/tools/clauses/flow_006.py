# python-kind: library
"""The clauses of FLOW-006, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_006 = "FLOW-006"
NO_ELSE = "no_else"
ELSE_AFTER_RETURN = "else_after_return"

CLAUSES = [
    (
        FLOW_006,
        0,
        "An `if` with no `else` is allowed.",
        NO_ELSE,
        ELSE_AFTER_RETURN,
    ),
    (
        FLOW_006,
        0,
        "An `else` after a `return` fails.",
        NO_ELSE,
        ELSE_AFTER_RETURN,
    ),
    (
        FLOW_006,
        0,
        "An `else` after a `raise` fails.",
        NO_ELSE,
        "else_after_raise",
    ),
    (
        FLOW_006,
        0,
        "An `else` after a `break` fails.",
        NO_ELSE,
        "else_after_break",
    ),
    (
        FLOW_006,
        0,
        "An `else` after a `continue` fails.",
        NO_ELSE,
        "else_after_continue",
    ),
    (
        FLOW_006,
        0,
        "An `elif` after a `return` fails.",
        NO_ELSE,
        "elif_after_return",
    ),
    (
        FLOW_006,
        0,
        "An `else` after a branch that does not leave is allowed.",
        "an_else_after_a_branch_that_does_not_leave",
        ELSE_AFTER_RETURN,
    ),
    (
        FLOW_006,
        0,
        "Only the last statement of the branch counts.",
        "a_branch_that_leaves_in_the_middle",
        ELSE_AFTER_RETURN,
    ),
]
