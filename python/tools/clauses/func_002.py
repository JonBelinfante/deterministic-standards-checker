# python-kind: library
"""The clauses of FUNC-002, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_002 = "FUNC-002"
SAMPLE_40_LINES = "40_lines"
SAMPLE_41_LINES = "41_lines"

CLAUSES = [
    (
        FUNC_002,
        0,
        "A function of 40 lines is allowed.",
        SAMPLE_40_LINES,
        SAMPLE_41_LINES,
    ),
    (
        FUNC_002,
        0,
        "A function of 41 lines fails.",
        SAMPLE_40_LINES,
        SAMPLE_41_LINES,
    ),
    (
        FUNC_002,
        0,
        "A method of 41 lines fails.",
        SAMPLE_40_LINES,
        "a_method_of_41_lines",
    ),
    (
        FUNC_002,
        0,
        "An async function of 41 lines fails.",
        SAMPLE_40_LINES,
        "an_async_function_of_41_lines",
    ),
    (
        FUNC_002,
        0,
        "A signature over many lines counts.",
        SAMPLE_40_LINES,
        "a_long_signature",
    ),
    (
        FUNC_002,
        0,
        "A decorator is not counted.",
        "a_decorator_is_not_counted",
        SAMPLE_41_LINES,
    ),
    (
        FUNC_002,
        0,
        "A short function is allowed.",
        "a_short_function",
        SAMPLE_41_LINES,
    ),
]
