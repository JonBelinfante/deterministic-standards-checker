# python-kind: library
"""The clauses of FLOW-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-003",
        0,
        "A loop that does more than append is allowed.",
        "a_loop_with_more_to_do",
        "a_loop_that_appends",
    ),
    (
        "FLOW-003",
        0,
        "A loop that only appends fails.",
        "a_loop_with_more_to_do",
        "a_loop_that_appends",
    ),
    (
        "FLOW-003",
        0,
        "A loop that appends under one `if` fails.",
        "a_loop_with_more_to_do",
        "a_loop_that_appends_under_an_if",
    ),
    (
        "FLOW-003",
        0,
        "An async loop that only appends fails.",
        "a_loop_with_more_to_do",
        "an_async_loop",
    ),
    (
        "FLOW-003",
        0,
        "An append of a computed value fails.",
        "a_loop_with_more_to_do",
        "an_append_of_a_value",
    ),
    (
        "FLOW-003",
        0,
        "The inner loop of two is judged.",
        "a_loop_with_more_to_do",
        "a_nested_loop",
    ),
    (
        "FLOW-003",
        0,
        "A loop that calls something else is allowed.",
        "a_loop_that_calls_something_else",
        "a_loop_that_appends",
    ),
    (
        "FLOW-003",
        0,
        "An `if` with an `else` is allowed.",
        "a_loop_with_an_else_branch",
        "a_loop_that_appends",
    ),
    (
        "FLOW-003",
        0,
        "A loop with an `else` is allowed.",
        "a_loop_with_a_loop_else",
        "a_loop_that_appends",
    ),
    (
        "FLOW-003",
        0,
        "A comprehension is what the loop becomes.",
        "a_comprehension",
        "a_loop_that_appends",
    ),
]
