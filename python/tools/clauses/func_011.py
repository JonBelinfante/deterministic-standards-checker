# python-kind: library
"""The clauses of FUNC-011, one for each statement."""

__all__ = ["CLAUSES"]

FUNC_011 = "FUNC-011"
EVERY_RETURN_HAS_A_VALUE = "every_return_has_a_value"
A_VALUE_AND_A_BARE_RETURN = "a_value_and_a_bare_return"

CLAUSES = [
    (
        FUNC_011,
        0,
        "Every return gives a value.",
        EVERY_RETURN_HAS_A_VALUE,
        A_VALUE_AND_A_BARE_RETURN,
    ),
    (
        FUNC_011,
        0,
        "No return gives a value.",
        "no_return_has_a_value",
        A_VALUE_AND_A_BARE_RETURN,
    ),
    (
        FUNC_011,
        0,
        "A bare return after a value fails.",
        EVERY_RETURN_HAS_A_VALUE,
        "a_bare_return_last",
    ),
    (
        FUNC_011,
        0,
        "`return None` is a value.",
        "return_none_is_a_value",
        A_VALUE_AND_A_BARE_RETURN,
    ),
    (
        FUNC_011,
        0,
        "A generator may use a bare return.",
        "a_generator_with_a_bare_return",
        A_VALUE_AND_A_BARE_RETURN,
    ),
    (
        FUNC_011,
        0,
        "A nested function is judged on its own.",
        "a_nested_function_returns_on_its_own",
        A_VALUE_AND_A_BARE_RETURN,
    ),
    (
        FUNC_011,
        0,
        "A method is judged.",
        EVERY_RETURN_HAS_A_VALUE,
        "a_method",
    ),
    (
        FUNC_011,
        0,
        "An async function is judged.",
        EVERY_RETURN_HAS_A_VALUE,
        "an_async_function",
    ),
    (
        FUNC_011,
        0,
        "Every bare return is reported.",
        EVERY_RETURN_HAS_A_VALUE,
        "every_bare_return_is_reported",
    ),
    (
        FUNC_011,
        0,
        "A function with no return is allowed.",
        "no_return",
        A_VALUE_AND_A_BARE_RETURN,
    ),
]
