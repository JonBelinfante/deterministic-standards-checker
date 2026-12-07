# python-kind: library
"""The clauses of CLS-002, one for each statement."""

__all__ = ["CLAUSES"]

CLS_002 = "CLS-002"
TWO_LEVELS = "two_levels"
THREE_LEVELS = "three_levels"

CLAUSES = [
    (
        CLS_002,
        0,
        "Two levels of inheritance are allowed.",
        TWO_LEVELS,
        THREE_LEVELS,
    ),
    (
        CLS_002,
        0,
        "Three levels fail.",
        TWO_LEVELS,
        THREE_LEVELS,
    ),
    (
        CLS_002,
        0,
        "A nested class is judged.",
        TWO_LEVELS,
        "a_nested_class",
    ),
    (
        CLS_002,
        0,
        "Every deep class is reported.",
        TWO_LEVELS,
        "every_deep_class_is_reported",
    ),
    (
        CLS_002,
        0,
        "A base outside the file does not count.",
        "bases_outside_the_file",
        THREE_LEVELS,
    ),
    (
        CLS_002,
        0,
        "A class with no base is allowed.",
        "no_bases",
        THREE_LEVELS,
    ),
]
