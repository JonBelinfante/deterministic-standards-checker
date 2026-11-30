# python-kind: library
"""The clauses of IDIOM-005, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_005 = "IDIOM-005"
ISINSTANCE = "isinstance"
TYPE_EQUALS = "type_equals"

CLAUSES = [
    (
        IDIOM_005,
        0,
        "`isinstance` is allowed.",
        ISINSTANCE,
        TYPE_EQUALS,
    ),
    (
        IDIOM_005,
        0,
        "`type(x) is T` is allowed.",
        "type_is",
        TYPE_EQUALS,
    ),
    (
        IDIOM_005,
        0,
        "A three-argument `type` call is allowed.",
        "type_with_three_arguments",
        TYPE_EQUALS,
    ),
    (
        IDIOM_005,
        0,
        "A comparison without `type` is allowed.",
        "a_name_called_type_later",
        TYPE_EQUALS,
    ),
    (
        IDIOM_005,
        0,
        "`type(x) == T` fails.",
        ISINSTANCE,
        TYPE_EQUALS,
    ),
    (
        IDIOM_005,
        0,
        "`type(x) != T` fails.",
        ISINSTANCE,
        "type_not_equal",
    ),
    (
        IDIOM_005,
        0,
        "`T == type(x)` fails.",
        ISINSTANCE,
        "type_on_the_right",
    ),
    (
        IDIOM_005,
        0,
        "`type(a) == type(b)` fails.",
        ISINSTANCE,
        "type_of_two_values",
    ),
]
