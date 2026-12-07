# python-kind: library
"""The clauses of FLOW-003, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_003 = "FLOW-003"
A_LOOP_WITH_MORE_TO_DO = "a_loop_with_more_to_do"
A_LOOP_THAT_APPENDS = "a_loop_that_appends"

CLAUSES = [
    (
        FLOW_003,
        0,
        "A loop that does more than append is allowed.",
        A_LOOP_WITH_MORE_TO_DO,
        A_LOOP_THAT_APPENDS,
    ),
    (
        FLOW_003,
        0,
        "A loop that only appends fails.",
        A_LOOP_WITH_MORE_TO_DO,
        A_LOOP_THAT_APPENDS,
    ),
    (
        FLOW_003,
        0,
        "A loop that appends under one `if` fails.",
        A_LOOP_WITH_MORE_TO_DO,
        "a_loop_that_appends_under_an_if",
    ),
    (
        FLOW_003,
        0,
        "An async loop that only appends fails.",
        A_LOOP_WITH_MORE_TO_DO,
        "an_async_loop",
    ),
    (
        FLOW_003,
        0,
        "An append of a computed value fails.",
        A_LOOP_WITH_MORE_TO_DO,
        "an_append_of_a_value",
    ),
    (
        FLOW_003,
        0,
        "The inner loop of two is judged.",
        A_LOOP_WITH_MORE_TO_DO,
        "a_nested_loop",
    ),
    (
        FLOW_003,
        0,
        "A loop that calls something else is allowed.",
        "a_loop_that_calls_something_else",
        A_LOOP_THAT_APPENDS,
    ),
    (
        FLOW_003,
        0,
        "An `if` with an `else` is allowed.",
        "a_loop_with_an_else_branch",
        A_LOOP_THAT_APPENDS,
    ),
    (
        FLOW_003,
        0,
        "A loop with an `else` is allowed.",
        "a_loop_with_a_loop_else",
        A_LOOP_THAT_APPENDS,
    ),
    (
        FLOW_003,
        0,
        "A comprehension is what the loop becomes.",
        "a_comprehension",
        A_LOOP_THAT_APPENDS,
    ),
]
