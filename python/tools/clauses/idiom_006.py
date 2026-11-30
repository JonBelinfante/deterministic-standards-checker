# python-kind: library
"""The clauses of IDIOM-006, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-006",
        0,
        "A comprehension is allowed.",
        "a_comprehension",
        "map_with_a_lambda",
    ),
    (
        "IDIOM-006",
        0,
        "`map` with a function is allowed.",
        "map_with_a_function",
        "map_with_a_lambda",
    ),
    (
        "IDIOM-006",
        0,
        "`filter` with a function is allowed.",
        "filter_with_a_function",
        "filter_with_a_lambda",
    ),
    (
        "IDIOM-006",
        0,
        "A lambda for `sorted` is allowed.",
        "a_lambda_for_sorted",
        "map_with_a_lambda",
    ),
    (
        "IDIOM-006",
        0,
        "`map` with a lambda fails.",
        "a_comprehension",
        "map_with_a_lambda",
    ),
    (
        "IDIOM-006",
        0,
        "`filter` with a lambda fails.",
        "a_comprehension",
        "filter_with_a_lambda",
    ),
]
