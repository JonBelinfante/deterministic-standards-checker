# python-kind: library
"""The clauses of FUNC-001, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_001 = "FUNC-001"
COMPLEXITY_8 = "complexity_8"
COMPLEXITY_9 = "complexity_9"

CLAUSES = [
    (
        FUNC_001,
        0,
        "A function of complexity 8 is allowed.",
        COMPLEXITY_8,
        COMPLEXITY_9,
    ),
    (
        FUNC_001,
        0,
        "A function of complexity 9 fails.",
        COMPLEXITY_8,
        COMPLEXITY_9,
    ),
    (
        FUNC_001,
        0,
        "Boolean operators count.",
        COMPLEXITY_8,
        "from_boolean_operators",
    ),
    (
        FUNC_001,
        0,
        "Loops, handlers, `assert` and comprehensions count.",
        COMPLEXITY_8,
        "from_loops_and_handlers",
    ),
    (
        FUNC_001,
        0,
        "A method is judged.",
        COMPLEXITY_8,
        "a_method",
    ),
    (
        FUNC_001,
        0,
        "An async function is judged.",
        COMPLEXITY_8,
        "an_async_function",
    ),
    (
        FUNC_001,
        0,
        "A nested function is judged on its own.",
        COMPLEXITY_8,
        "a_nested_function",
    ),
    (
        FUNC_001,
        0,
        "Two smaller functions are allowed.",
        "a_big_function_split_in_two",
        COMPLEXITY_9,
    ),
    (
        FUNC_001,
        0,
        "A simple function is allowed.",
        "a_simple_function",
        COMPLEXITY_9,
    ),
]
