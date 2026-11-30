# python-kind: library
"""The clauses of FLOW-007, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_007 = "FLOW-007"
LOOPS_WITHOUT_ELSE = "loops_without_else"
FOR_ELSE = "for_else"

CLAUSES = [
    (
        FLOW_007,
        0,
        "A loop with no `else` is allowed.",
        LOOPS_WITHOUT_ELSE,
        FOR_ELSE,
    ),
    (
        FLOW_007,
        0,
        "A `for` with an `else` fails.",
        LOOPS_WITHOUT_ELSE,
        FOR_ELSE,
    ),
    (
        FLOW_007,
        0,
        "A `while` with an `else` fails.",
        LOOPS_WITHOUT_ELSE,
        "while_else",
    ),
    (
        FLOW_007,
        0,
        "An async `for` with an `else` fails.",
        LOOPS_WITHOUT_ELSE,
        "an_async_for_else",
    ),
    (
        FLOW_007,
        0,
        "An `if` with an `else` is allowed.",
        "an_if_else",
        FOR_ELSE,
    ),
]
