# python-kind: library
"""The clauses of DOC-007, one for each statement."""

__all__ = ["CLAUSES"]

DOC_007 = "DOC-007"
RETURNS_IS_DOCUMENTED = "returns_is_documented"
RETURNS_IS_NOT_DOCUMENTED = "returns_is_not_documented"
YIELDS_IS_DOCUMENTED = "yields_is_documented"

CLAUSES = [
    (
        DOC_007,
        0,
        "A function that returns a value documents `Returns:`.",
        RETURNS_IS_DOCUMENTED,
        RETURNS_IS_NOT_DOCUMENTED,
    ),
    (
        DOC_007,
        0,
        "A generator documents `Yields:`.",
        YIELDS_IS_DOCUMENTED,
        "yields_is_not_documented",
    ),
    (
        DOC_007,
        0,
        "A return in a branch counts.",
        RETURNS_IS_DOCUMENTED,
        "a_return_in_a_branch",
    ),
    (
        DOC_007,
        0,
        "An async function that returns a value documents it.",
        RETURNS_IS_DOCUMENTED,
        "an_async_function",
    ),
    (
        DOC_007,
        0,
        "A method that returns a value documents it.",
        RETURNS_IS_DOCUMENTED,
        "a_method",
    ),
    (
        DOC_007,
        0,
        "A generator that uses `yield from` documents `Yields:`.",
        YIELDS_IS_DOCUMENTED,
        "yield_from",
    ),
    (
        DOC_007,
        0,
        "`Returns:` does not stand for `Yields:`.",
        YIELDS_IS_DOCUMENTED,
        "returns_documented_but_yields",
    ),
    (
        DOC_007,
        0,
        "A bare `return` gives no value.",
        "no_value_is_returned",
        RETURNS_IS_NOT_DOCUMENTED,
    ),
    (
        DOC_007,
        0,
        "`return None` gives no value.",
        "none_is_returned",
        RETURNS_IS_NOT_DOCUMENTED,
    ),
    (
        DOC_007,
        0,
        "A function inside a function is judged on its own.",
        "a_nested_function_returns",
        RETURNS_IS_NOT_DOCUMENTED,
    ),
    (
        DOC_007,
        0,
        "A function with no docstring is not judged.",
        "no_docstring",
        RETURNS_IS_NOT_DOCUMENTED,
    ),
]
