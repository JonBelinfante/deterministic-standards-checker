# python-kind: library
"""The clauses of IDIOM-006, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_006 = "IDIOM-006"
A_COMPREHENSION = "a_comprehension"
MAP_WITH_A_LAMBDA = "map_with_a_lambda"

CLAUSES = [
    (
        IDIOM_006,
        0,
        "A comprehension is allowed.",
        A_COMPREHENSION,
        MAP_WITH_A_LAMBDA,
    ),
    (
        IDIOM_006,
        0,
        "`map` with a function is allowed.",
        "map_with_a_function",
        MAP_WITH_A_LAMBDA,
    ),
    (
        IDIOM_006,
        0,
        "`filter` with a function is allowed.",
        "filter_with_a_function",
        "filter_with_a_lambda",
    ),
    (
        IDIOM_006,
        0,
        "A lambda for `sorted` is allowed.",
        "a_lambda_for_sorted",
        MAP_WITH_A_LAMBDA,
    ),
    (
        IDIOM_006,
        0,
        "`map` with a lambda fails.",
        A_COMPREHENSION,
        MAP_WITH_A_LAMBDA,
    ),
    (
        IDIOM_006,
        0,
        "`filter` with a lambda fails.",
        A_COMPREHENSION,
        "filter_with_a_lambda",
    ),
]
