# python-kind: library
"""The clauses of IDIOM-012, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_012 = "IDIOM-012"
IS_NOT = "is_not"
NOT_IS = "not_is"
NOT_IN = "not_in"

CLAUSES = [
    (
        IDIOM_012,
        0,
        "`is not` is allowed.",
        IS_NOT,
        NOT_IS,
    ),
    (
        IDIOM_012,
        0,
        "`not in` is allowed.",
        NOT_IN,
        NOT_IN,
    ),
    (
        IDIOM_012,
        0,
        "A plain `not` is allowed.",
        "a_plain_not",
        NOT_IS,
    ),
    (
        IDIOM_012,
        0,
        "`not a == b` is allowed.",
        "not_of_an_equality",
        NOT_IS,
    ),
    (
        IDIOM_012,
        0,
        "`not` of a call is allowed.",
        "not_of_a_call",
        NOT_IS,
    ),
    (
        IDIOM_012,
        0,
        "`not x is y` fails.",
        IS_NOT,
        NOT_IS,
    ),
    (
        IDIOM_012,
        0,
        "`not x in y` fails.",
        IS_NOT,
        NOT_IN,
    ),
    (
        IDIOM_012,
        0,
        "`not (x is y)` fails.",
        IS_NOT,
        "not_with_brackets",
    ),
    (
        IDIOM_012,
        0,
        "A negated test in an `if` fails.",
        IS_NOT,
        "in_an_if",
    ),
]
