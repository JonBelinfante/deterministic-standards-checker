# python-kind: library
"""The clauses of FUNC-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-002",
        0,
        "A function of 40 lines is allowed.",
        "40_lines",
        "41_lines",
    ),
    (
        "FUNC-002",
        0,
        "A function of 41 lines fails.",
        "40_lines",
        "41_lines",
    ),
    (
        "FUNC-002",
        0,
        "A method of 41 lines fails.",
        "40_lines",
        "a_method_of_41_lines",
    ),
    (
        "FUNC-002",
        0,
        "An async function of 41 lines fails.",
        "40_lines",
        "an_async_function_of_41_lines",
    ),
    (
        "FUNC-002",
        0,
        "A signature over many lines counts.",
        "40_lines",
        "a_long_signature",
    ),
    (
        "FUNC-002",
        0,
        "A decorator is not counted.",
        "a_decorator_is_not_counted",
        "41_lines",
    ),
    (
        "FUNC-002",
        0,
        "A short function is allowed.",
        "a_short_function",
        "41_lines",
    ),
]
