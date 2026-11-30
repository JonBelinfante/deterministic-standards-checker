# python-kind: library
"""The clauses of CLS-005, one for each statement."""

__all__ = ["CLAUSES"]

CLS_005 = "CLS-005"
EQ_AND_HASH = "eq_and_hash"
EQ_ONLY = "eq_only"

CLAUSES = [
    (
        CLS_005,
        0,
        "A class with `__eq__` and `__hash__` is allowed.",
        EQ_AND_HASH,
        EQ_ONLY,
    ),
    (
        CLS_005,
        0,
        "A class with `__eq__` and `__hash__ = None` is allowed.",
        "eq_with_hash_none",
        EQ_ONLY,
    ),
    (
        CLS_005,
        0,
        "A class with `__eq__` and no `__hash__` fails.",
        EQ_AND_HASH,
        EQ_ONLY,
    ),
    (
        CLS_005,
        0,
        "A nested class is judged.",
        EQ_AND_HASH,
        "eq_in_a_nested_class",
    ),
    (
        CLS_005,
        0,
        "A `__hash__` in another class does not count.",
        EQ_AND_HASH,
        "hash_in_another_class",
    ),
    (
        CLS_005,
        0,
        "A class with no `__eq__` is not judged.",
        "no_eq",
        EQ_ONLY,
    ),
    (
        CLS_005,
        0,
        "A class with only `__hash__` is not judged.",
        "hash_only",
        EQ_ONLY,
    ),
]
