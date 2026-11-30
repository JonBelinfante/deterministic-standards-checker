# python-kind: library
"""The clauses of FLOW-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-007",
        0,
        "A loop with no `else` is allowed.",
        "loops_without_else",
        "for_else",
    ),
    (
        "FLOW-007",
        0,
        "A `for` with an `else` fails.",
        "loops_without_else",
        "for_else",
    ),
    (
        "FLOW-007",
        0,
        "A `while` with an `else` fails.",
        "loops_without_else",
        "while_else",
    ),
    (
        "FLOW-007",
        0,
        "An async `for` with an `else` fails.",
        "loops_without_else",
        "an_async_for_else",
    ),
    (
        "FLOW-007",
        0,
        "An `if` with an `else` is allowed.",
        "an_if_else",
        "for_else",
    ),
]
