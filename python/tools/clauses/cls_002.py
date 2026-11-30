# python-kind: library
"""The clauses of CLS-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-002",
        0,
        "Two levels of inheritance are allowed.",
        "two_levels",
        "three_levels",
    ),
    (
        "CLS-002",
        0,
        "Three levels fail.",
        "two_levels",
        "three_levels",
    ),
    (
        "CLS-002",
        0,
        "A nested class is judged.",
        "two_levels",
        "a_nested_class",
    ),
    (
        "CLS-002",
        0,
        "Every deep class is reported.",
        "two_levels",
        "every_deep_class_is_reported",
    ),
    (
        "CLS-002",
        0,
        "A base outside the file does not count.",
        "bases_outside_the_file",
        "three_levels",
    ),
    (
        "CLS-002",
        0,
        "A class with no base is allowed.",
        "no_bases",
        "three_levels",
    ),
]
