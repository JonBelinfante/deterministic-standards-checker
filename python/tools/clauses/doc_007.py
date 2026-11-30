# python-kind: library
"""The clauses of DOC-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-007",
        0,
        "A function that returns a value documents `Returns:`.",
        "returns_is_documented",
        "returns_is_not_documented",
    ),
    (
        "DOC-007",
        0,
        "A generator documents `Yields:`.",
        "yields_is_documented",
        "yields_is_not_documented",
    ),
    (
        "DOC-007",
        0,
        "A return in a branch counts.",
        "returns_is_documented",
        "a_return_in_a_branch",
    ),
    (
        "DOC-007",
        0,
        "An async function that returns a value documents it.",
        "returns_is_documented",
        "an_async_function",
    ),
    (
        "DOC-007",
        0,
        "A method that returns a value documents it.",
        "returns_is_documented",
        "a_method",
    ),
    (
        "DOC-007",
        0,
        "A generator that uses `yield from` documents `Yields:`.",
        "yields_is_documented",
        "yield_from",
    ),
    (
        "DOC-007",
        0,
        "`Returns:` does not stand for `Yields:`.",
        "yields_is_documented",
        "returns_documented_but_yields",
    ),
    (
        "DOC-007",
        0,
        "A bare `return` gives no value.",
        "no_value_is_returned",
        "returns_is_not_documented",
    ),
    (
        "DOC-007",
        0,
        "`return None` gives no value.",
        "none_is_returned",
        "returns_is_not_documented",
    ),
    (
        "DOC-007",
        0,
        "A function inside a function is judged on its own.",
        "a_nested_function_returns",
        "returns_is_not_documented",
    ),
    (
        "DOC-007",
        0,
        "A function with no docstring is not judged.",
        "no_docstring",
        "returns_is_not_documented",
    ),
]
