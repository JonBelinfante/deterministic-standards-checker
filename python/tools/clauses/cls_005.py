# python-kind: library
"""The clauses of CLS-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CLS-005",
        0,
        "A class with `__eq__` and `__hash__` is allowed.",
        "eq_and_hash",
        "eq_only",
    ),
    (
        "CLS-005",
        0,
        "A class with `__eq__` and `__hash__ = None` is allowed.",
        "eq_with_hash_none",
        "eq_only",
    ),
    (
        "CLS-005",
        0,
        "A class with `__eq__` and no `__hash__` fails.",
        "eq_and_hash",
        "eq_only",
    ),
    (
        "CLS-005",
        0,
        "A nested class is judged.",
        "eq_and_hash",
        "eq_in_a_nested_class",
    ),
    (
        "CLS-005",
        0,
        "A `__hash__` in another class does not count.",
        "eq_and_hash",
        "hash_in_another_class",
    ),
    (
        "CLS-005",
        0,
        "A class with no `__eq__` is not judged.",
        "no_eq",
        "eq_only",
    ),
    (
        "CLS-005",
        0,
        "A class with only `__hash__` is not judged.",
        "hash_only",
        "eq_only",
    ),
]
