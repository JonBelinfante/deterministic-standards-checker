# python-kind: library
"""The clauses of SCOPE-005, one for each statement."""

__all__ = ["CLAUSES"]

SCOPE_005 = "SCOPE-005"
A_DEFAULT_ARGUMENT = "a_default_argument"
A_LAMBDA_IN_A_LOOP = "a_lambda_in_a_loop"

CLAUSES = [
    (
        SCOPE_005,
        0,
        "A default argument is allowed.",
        A_DEFAULT_ARGUMENT,
        A_LAMBDA_IN_A_LOOP,
    ),
    (
        SCOPE_005,
        0,
        "A function made outside the loop is allowed.",
        "a_function_outside_the_loop",
        "a_function_in_a_loop",
    ),
    (
        SCOPE_005,
        0,
        "A loop that makes no function is allowed.",
        "a_loop_that_makes_no_function",
        A_LAMBDA_IN_A_LOOP,
    ),
    (
        SCOPE_005,
        0,
        "A lambda that does not read the variable is allowed.",
        "a_lambda_that_does_not_read_the_variable",
        A_LAMBDA_IN_A_LOOP,
    ),
    (
        SCOPE_005,
        0,
        "A lambda in a loop that reads the variable fails.",
        A_DEFAULT_ARGUMENT,
        A_LAMBDA_IN_A_LOOP,
    ),
    (
        SCOPE_005,
        0,
        "A function in a loop that reads the variable fails.",
        A_DEFAULT_ARGUMENT,
        "a_function_in_a_loop",
    ),
    (
        SCOPE_005,
        0,
        "A lambda in a comprehension fails.",
        A_DEFAULT_ARGUMENT,
        "a_lambda_in_a_comprehension",
    ),
]
