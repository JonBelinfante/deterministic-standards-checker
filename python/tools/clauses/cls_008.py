# python-kind: library
"""The clauses of CLS-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-008",
        0,
        "A class with no `__del__` is allowed.",
        "no_del",
        "a_del_method",
    ),
    (
        "CLS-008",
        0,
        "A `__del__` method fails.",
        "no_del",
        "a_del_method",
    ),
    (
        "CLS-008",
        0,
        "A `__del__` in a nested class fails.",
        "no_del",
        "in_a_nested_class",
    ),
]
