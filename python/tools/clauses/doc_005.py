# python-kind: library
"""The clauses of DOC-005, one for each statement."""

__all__ = ["CLAUSES"]

DOC_005 = "DOC-005"
YIELDS_FOR_A_GENERATOR = "yields_for_a_generator"
RETURNS_FOR_A_GENERATOR = "returns_for_a_generator"

CLAUSES = [
    (
        DOC_005,
        0,
        "A generator documents `Yields:`.",
        YIELDS_FOR_A_GENERATOR,
        RETURNS_FOR_A_GENERATOR,
    ),
    (
        DOC_005,
        0,
        "A generator that uses `yield from` documents `Yields:`.",
        YIELDS_FOR_A_GENERATOR,
        "returns_for_yield_from",
    ),
    (
        DOC_005,
        0,
        "An async generator documents `Yields:`.",
        YIELDS_FOR_A_GENERATOR,
        "returns_for_an_async_generator",
    ),
    (
        DOC_005,
        0,
        "A generator method documents `Yields:`.",
        YIELDS_FOR_A_GENERATOR,
        "returns_in_a_method",
    ),
    (
        DOC_005,
        0,
        "A function that is not a generator documents `Returns:`.",
        "returns_for_a_function",
        RETURNS_FOR_A_GENERATOR,
    ),
    (
        DOC_005,
        0,
        (
            "A generator inside a function does not make the function "
            "one."
        ),
        "a_generator_inside_a_function",
        RETURNS_FOR_A_GENERATOR,
    ),
    (
        DOC_005,
        0,
        "A generator that has no `Returns:` is allowed.",
        "a_generator_with_no_returns",
        RETURNS_FOR_A_GENERATOR,
    ),
]
