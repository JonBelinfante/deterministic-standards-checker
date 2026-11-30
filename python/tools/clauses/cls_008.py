# python-kind: library
"""The clauses of CLS-008, one for each statement."""

__all__ = ["CLAUSES"]

CLS_008 = "CLS-008"
NO_DEL = "no_del"

CLAUSES = [
    (
        CLS_008,
        0,
        "A class with no `__del__` is allowed.",
        NO_DEL,
        "a_del_method",
    ),
    (
        CLS_008,
        0,
        "A `__del__` method fails.",
        NO_DEL,
        "a_del_method",
    ),
    (
        CLS_008,
        0,
        "A `__del__` in a nested class fails.",
        NO_DEL,
        "in_a_nested_class",
    ),
]
