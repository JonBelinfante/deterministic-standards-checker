# python-kind: library
"""The clauses of FLOW-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-006",
        0,
        "An `if` with no `else` is allowed.",
        "no_else",
        "else_after_return",
    ),
    (
        "FLOW-006",
        0,
        "An `else` after a `return` fails.",
        "no_else",
        "else_after_return",
    ),
    (
        "FLOW-006",
        0,
        "An `else` after a `raise` fails.",
        "no_else",
        "else_after_raise",
    ),
    (
        "FLOW-006",
        0,
        "An `else` after a `break` fails.",
        "no_else",
        "else_after_break",
    ),
    (
        "FLOW-006",
        0,
        "An `else` after a `continue` fails.",
        "no_else",
        "else_after_continue",
    ),
    (
        "FLOW-006",
        0,
        "An `elif` after a `return` fails.",
        "no_else",
        "elif_after_return",
    ),
    (
        "FLOW-006",
        0,
        "An `else` after a branch that does not leave is allowed.",
        "an_else_after_a_branch_that_does_not_leave",
        "else_after_return",
    ),
    (
        "FLOW-006",
        0,
        "Only the last statement of the branch counts.",
        "a_branch_that_leaves_in_the_middle",
        "else_after_return",
    ),
]
