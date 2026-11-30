# python-kind: library
"""The clauses of IDIOM-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-005",
        0,
        "`isinstance` is allowed.",
        "isinstance",
        "type_equals",
    ),
    (
        "IDIOM-005",
        0,
        "`type(x) is T` is allowed.",
        "type_is",
        "type_equals",
    ),
    (
        "IDIOM-005",
        0,
        "A three-argument `type` call is allowed.",
        "type_with_three_arguments",
        "type_equals",
    ),
    (
        "IDIOM-005",
        0,
        "A comparison without `type` is allowed.",
        "a_name_called_type_later",
        "type_equals",
    ),
    (
        "IDIOM-005",
        0,
        "`type(x) == T` fails.",
        "isinstance",
        "type_equals",
    ),
    (
        "IDIOM-005",
        0,
        "`type(x) != T` fails.",
        "isinstance",
        "type_not_equal",
    ),
    (
        "IDIOM-005",
        0,
        "`T == type(x)` fails.",
        "isinstance",
        "type_on_the_right",
    ),
    (
        "IDIOM-005",
        0,
        "`type(a) == type(b)` fails.",
        "isinstance",
        "type_of_two_values",
    ),
]
