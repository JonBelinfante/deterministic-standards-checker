# python-kind: library
"""The clauses of FUNC-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-008",
        0,
        "Four returns are allowed.",
        "four_returns",
        "five_returns",
    ),
    (
        "FUNC-008",
        0,
        "Five returns fail.",
        "four_returns",
        "five_returns",
    ),
    (
        "FUNC-008",
        0,
        "A method is judged.",
        "four_returns",
        "a_method",
    ),
    (
        "FUNC-008",
        0,
        "An async function is judged.",
        "four_returns",
        "an_async_function",
    ),
    (
        "FUNC-008",
        0,
        "A return in a nested function belongs to it.",
        "a_nested_function_has_its_own",
        "five_returns",
    ),
    (
        "FUNC-008",
        0,
        "One return is allowed.",
        "one_return",
        "five_returns",
    ),
]
