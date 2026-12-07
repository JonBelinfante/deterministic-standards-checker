# python-kind: library
"""The clauses of CLS-011, one for each statement."""

__all__ = ["CLAUSES"]

CLS_011 = "CLS-011"
ALL_FOUR = "all_four"
ONLY_LT = "only_lt"

CLAUSES = [
    (
        CLS_011,
        0,
        "A class with all four ordering methods is allowed.",
        ALL_FOUR,
        ONLY_LT,
    ),
    (
        CLS_011,
        0,
        "A class with only `__lt__` fails.",
        ALL_FOUR,
        ONLY_LT,
    ),
    (
        CLS_011,
        0,
        "A class with three of the four fails.",
        ALL_FOUR,
        "three_of_four",
    ),
    (
        CLS_011,
        0,
        "A class with `__lt__` and `__gt__` fails.",
        ALL_FOUR,
        "lt_and_gt",
    ),
    (
        CLS_011,
        0,
        "A nested class is judged.",
        ALL_FOUR,
        "a_nested_class",
    ),
    (
        CLS_011,
        0,
        "`total_ordering` stands for the other methods.",
        "total_ordering",
        ONLY_LT,
    ),
    (
        CLS_011,
        0,
        "A dotted `total_ordering` is read by its last name.",
        "a_dotted_total_ordering",
        ONLY_LT,
    ),
    (
        CLS_011,
        0,
        "Another decorator does not stand for them.",
        "total_ordering",
        "a_decorator_that_is_not_total_ordering",
    ),
    (
        CLS_011,
        0,
        "A class with none is not judged.",
        "none",
        ONLY_LT,
    ),
]
