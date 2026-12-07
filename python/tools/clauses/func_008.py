# python-kind: library
"""The clauses of FUNC-008, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_008 = "FUNC-008"
FOUR_RETURNS = "four_returns"
FIVE_RETURNS = "five_returns"

CLAUSES = [
    (
        FUNC_008,
        0,
        "Four returns are allowed.",
        FOUR_RETURNS,
        FIVE_RETURNS,
    ),
    (
        FUNC_008,
        0,
        "Five returns fail.",
        FOUR_RETURNS,
        FIVE_RETURNS,
    ),
    (
        FUNC_008,
        0,
        "A method is judged.",
        FOUR_RETURNS,
        "a_method",
    ),
    (
        FUNC_008,
        0,
        "An async function is judged.",
        FOUR_RETURNS,
        "an_async_function",
    ),
    (
        FUNC_008,
        0,
        "A return in a nested function belongs to it.",
        "a_nested_function_has_its_own",
        FIVE_RETURNS,
    ),
    (
        FUNC_008,
        0,
        "One return is allowed.",
        "one_return",
        FIVE_RETURNS,
    ),
]
