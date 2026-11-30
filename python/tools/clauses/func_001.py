# python-kind: library
"""The clauses of FUNC-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-001",
        0,
        "A function of complexity 8 is allowed.",
        "complexity_8",
        "complexity_9",
    ),
    (
        "FUNC-001",
        0,
        "A function of complexity 9 fails.",
        "complexity_8",
        "complexity_9",
    ),
    (
        "FUNC-001",
        0,
        "Boolean operators count.",
        "complexity_8",
        "from_boolean_operators",
    ),
    (
        "FUNC-001",
        0,
        "Loops, handlers, `assert` and comprehensions count.",
        "complexity_8",
        "from_loops_and_handlers",
    ),
    (
        "FUNC-001",
        0,
        "A method is judged.",
        "complexity_8",
        "a_method",
    ),
    (
        "FUNC-001",
        0,
        "An async function is judged.",
        "complexity_8",
        "an_async_function",
    ),
    (
        "FUNC-001",
        0,
        "A nested function is judged on its own.",
        "complexity_8",
        "a_nested_function",
    ),
    (
        "FUNC-001",
        0,
        "Two smaller functions are allowed.",
        "a_big_function_split_in_two",
        "complexity_9",
    ),
    (
        "FUNC-001",
        0,
        "A simple function is allowed.",
        "a_simple_function",
        "complexity_9",
    ),
]
