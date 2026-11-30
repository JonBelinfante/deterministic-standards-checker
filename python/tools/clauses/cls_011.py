# python-kind: library
"""The clauses of CLS-011, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-011",
        0,
        "A class with all four ordering methods is allowed.",
        "all_four",
        "only_lt",
    ),
    (
        "CLS-011",
        0,
        "A class with only `__lt__` fails.",
        "all_four",
        "only_lt",
    ),
    (
        "CLS-011",
        0,
        "A class with three of the four fails.",
        "all_four",
        "three_of_four",
    ),
    (
        "CLS-011",
        0,
        "A class with `__lt__` and `__gt__` fails.",
        "all_four",
        "lt_and_gt",
    ),
    (
        "CLS-011",
        0,
        "A nested class is judged.",
        "all_four",
        "a_nested_class",
    ),
    (
        "CLS-011",
        0,
        "`total_ordering` stands for the other methods.",
        "total_ordering",
        "only_lt",
    ),
    (
        "CLS-011",
        0,
        "A dotted `total_ordering` is read by its last name.",
        "a_dotted_total_ordering",
        "only_lt",
    ),
    (
        "CLS-011",
        0,
        "Another decorator does not stand for them.",
        "total_ordering",
        "a_decorator_that_is_not_total_ordering",
    ),
    (
        "CLS-011",
        0,
        "A class with none is not judged.",
        "none",
        "only_lt",
    ),
]
