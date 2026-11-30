# python-kind: library
"""The clauses of CLS-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-007",
        0,
        "A method with `self` or `cls` is allowed.",
        "no_static_methods",
        "a_static_method",
    ),
    (
        "CLS-007",
        0,
        "A static method fails.",
        "no_static_methods",
        "a_static_method",
    ),
    (
        "CLS-007",
        0,
        "A static method with another decorator fails.",
        "no_static_methods",
        "with_another_decorator",
    ),
    (
        "CLS-007",
        0,
        "A static method of a nested class fails.",
        "no_static_methods",
        "in_a_nested_class",
    ),
    (
        "CLS-007",
        0,
        "A dotted decorator is read by its last name.",
        "no_static_methods",
        "a_dotted_decorator",
    ),
]
