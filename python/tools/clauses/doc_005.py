# python-kind: library
"""The clauses of DOC-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-005",
        0,
        "A generator documents `Yields:`.",
        "yields_for_a_generator",
        "returns_for_a_generator",
    ),
    (
        "DOC-005",
        0,
        "A generator that uses `yield from` documents `Yields:`.",
        "yields_for_a_generator",
        "returns_for_yield_from",
    ),
    (
        "DOC-005",
        0,
        "An async generator documents `Yields:`.",
        "yields_for_a_generator",
        "returns_for_an_async_generator",
    ),
    (
        "DOC-005",
        0,
        "A generator method documents `Yields:`.",
        "yields_for_a_generator",
        "returns_in_a_method",
    ),
    (
        "DOC-005",
        0,
        "A function that is not a generator documents `Returns:`.",
        "returns_for_a_function",
        "returns_for_a_generator",
    ),
    (
        "DOC-005",
        0,
        (
            "A generator inside a function does not make the function "
            "one."
        ),
        "a_generator_inside_a_function",
        "returns_for_a_generator",
    ),
    (
        "DOC-005",
        0,
        "A generator that has no `Returns:` is allowed.",
        "a_generator_with_no_returns",
        "returns_for_a_generator",
    ),
]
