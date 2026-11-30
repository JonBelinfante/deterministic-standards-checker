# python-kind: library
"""The clauses of IDIOM-012, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-012",
        0,
        "`is not` is allowed.",
        "is_not",
        "not_is",
    ),
    (
        "IDIOM-012",
        0,
        "`not in` is allowed.",
        "not_in",
        "not_in",
    ),
    (
        "IDIOM-012",
        0,
        "A plain `not` is allowed.",
        "a_plain_not",
        "not_is",
    ),
    (
        "IDIOM-012",
        0,
        "`not a == b` is allowed.",
        "not_of_an_equality",
        "not_is",
    ),
    (
        "IDIOM-012",
        0,
        "`not` of a call is allowed.",
        "not_of_a_call",
        "not_is",
    ),
    (
        "IDIOM-012",
        0,
        "`not x is y` fails.",
        "is_not",
        "not_is",
    ),
    (
        "IDIOM-012",
        0,
        "`not x in y` fails.",
        "is_not",
        "not_in",
    ),
    (
        "IDIOM-012",
        0,
        "`not (x is y)` fails.",
        "is_not",
        "not_with_brackets",
    ),
    (
        "IDIOM-012",
        0,
        "A negated test in an `if` fails.",
        "is_not",
        "in_an_if",
    ),
]
