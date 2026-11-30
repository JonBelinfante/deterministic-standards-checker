# python-kind: library
"""The clauses of FUNC-011, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "FUNC-011",
        0,
        "Every return gives a value.",
        "every_return_has_a_value",
        "a_value_and_a_bare_return",
    ),
    (
        "FUNC-011",
        0,
        "No return gives a value.",
        "no_return_has_a_value",
        "a_value_and_a_bare_return",
    ),
    (
        "FUNC-011",
        0,
        "A bare return after a value fails.",
        "every_return_has_a_value",
        "a_bare_return_last",
    ),
    (
        "FUNC-011",
        0,
        "`return None` is a value.",
        "return_none_is_a_value",
        "a_value_and_a_bare_return",
    ),
    (
        "FUNC-011",
        0,
        "A generator may use a bare return.",
        "a_generator_with_a_bare_return",
        "a_value_and_a_bare_return",
    ),
    (
        "FUNC-011",
        0,
        "A nested function is judged on its own.",
        "a_nested_function_returns_on_its_own",
        "a_value_and_a_bare_return",
    ),
    (
        "FUNC-011",
        0,
        "A method is judged.",
        "every_return_has_a_value",
        "a_method",
    ),
    (
        "FUNC-011",
        0,
        "An async function is judged.",
        "every_return_has_a_value",
        "an_async_function",
    ),
    (
        "FUNC-011",
        0,
        "Every bare return is reported.",
        "every_return_has_a_value",
        "every_bare_return_is_reported",
    ),
    (
        "FUNC-011",
        0,
        "A function with no return is allowed.",
        "no_return",
        "a_value_and_a_bare_return",
    ),
]
