# python-kind: library
"""The clauses of CLS-007, one for each statement."""

__all__ = ["CLAUSES"]

CLS_007 = "CLS-007"
NO_STATIC_METHODS = "no_static_methods"

CLAUSES = [
    (
        CLS_007,
        0,
        "A method with `self` or `cls` is allowed.",
        NO_STATIC_METHODS,
        "a_static_method",
    ),
    (
        CLS_007,
        0,
        "A static method fails.",
        NO_STATIC_METHODS,
        "a_static_method",
    ),
    (
        CLS_007,
        0,
        "A static method with another decorator fails.",
        NO_STATIC_METHODS,
        "with_another_decorator",
    ),
    (
        CLS_007,
        0,
        "A static method of a nested class fails.",
        NO_STATIC_METHODS,
        "in_a_nested_class",
    ),
    (
        CLS_007,
        0,
        "A dotted decorator is read by its last name.",
        NO_STATIC_METHODS,
        "a_dotted_decorator",
    ),
]
