# python-kind: library
"""The clauses of FLOW-014, one for each statement."""

__all__ = ["CLAUSES"]

FLOW_014 = "FLOW-014"
NO_RETURN = "no_return"
A_BARE_RETURN_AT_THE_END = "a_bare_return_at_the_end"

CLAUSES = [
    (
        FLOW_014,
        0,
        "A function with no `return` is allowed.",
        NO_RETURN,
        A_BARE_RETURN_AT_THE_END,
    ),
    (
        FLOW_014,
        0,
        "A bare `return` at the end fails.",
        NO_RETURN,
        A_BARE_RETURN_AT_THE_END,
    ),
    (
        FLOW_014,
        0,
        "A `return None` at the end fails.",
        NO_RETURN,
        "a_return_none_at_the_end",
    ),
    (
        FLOW_014,
        0,
        "A method is judged.",
        NO_RETURN,
        "in_a_method",
    ),
    (
        FLOW_014,
        0,
        "An async function is judged.",
        NO_RETURN,
        "an_async_function",
    ),
    (
        FLOW_014,
        0,
        "A function of only a `return` fails.",
        NO_RETURN,
        "only_a_return",
    ),
    (
        FLOW_014,
        0,
        "An early return does not excuse the last one.",
        NO_RETURN,
        "with_an_early_return_too",
    ),
    (
        FLOW_014,
        0,
        "A `return` with a value is allowed.",
        "a_return_with_a_value",
        A_BARE_RETURN_AT_THE_END,
    ),
    (
        FLOW_014,
        0,
        "A `return` in the middle is allowed.",
        "a_return_in_the_middle",
        A_BARE_RETURN_AT_THE_END,
    ),
    (
        FLOW_014,
        0,
        "A function that returns values may end in `return None`.",
        "a_return_at_the_end_when_values_are_returned",
        A_BARE_RETURN_AT_THE_END,
    ),
    (
        FLOW_014,
        0,
        "A function with a value elsewhere may end in `return`.",
        "a_return_none_with_a_value_elsewhere",
        A_BARE_RETURN_AT_THE_END,
    ),
]
