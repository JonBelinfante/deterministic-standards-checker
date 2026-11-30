# python-kind: library
"""The clauses of FLOW-014, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FLOW-014",
        0,
        "A function with no `return` is allowed.",
        "no_return",
        "a_bare_return_at_the_end",
    ),
    (
        "FLOW-014",
        0,
        "A bare `return` at the end fails.",
        "no_return",
        "a_bare_return_at_the_end",
    ),
    (
        "FLOW-014",
        0,
        "A `return None` at the end fails.",
        "no_return",
        "a_return_none_at_the_end",
    ),
    (
        "FLOW-014",
        0,
        "A method is judged.",
        "no_return",
        "in_a_method",
    ),
    (
        "FLOW-014",
        0,
        "An async function is judged.",
        "no_return",
        "an_async_function",
    ),
    (
        "FLOW-014",
        0,
        "A function of only a `return` fails.",
        "no_return",
        "only_a_return",
    ),
    (
        "FLOW-014",
        0,
        "An early return does not excuse the last one.",
        "no_return",
        "with_an_early_return_too",
    ),
    (
        "FLOW-014",
        0,
        "A `return` with a value is allowed.",
        "a_return_with_a_value",
        "a_bare_return_at_the_end",
    ),
    (
        "FLOW-014",
        0,
        "A `return` in the middle is allowed.",
        "a_return_in_the_middle",
        "a_bare_return_at_the_end",
    ),
    (
        "FLOW-014",
        0,
        "A function that returns values may end in `return None`.",
        "a_return_at_the_end_when_values_are_returned",
        "a_bare_return_at_the_end",
    ),
    (
        "FLOW-014",
        0,
        "A function with a value elsewhere may end in `return`.",
        "a_return_none_with_a_value_elsewhere",
        "a_bare_return_at_the_end",
    ),
]
