# python-kind: library
"""The clauses of IDIOM-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-004",
        0,
        "`is None` is allowed.",
        "is_none",
        "equals_none",
    ),
    (
        "IDIOM-004",
        0,
        "`is not None` is allowed.",
        "is_not_none",
        "equals_none",
    ),
    (
        "IDIOM-004",
        0,
        "The value itself is allowed.",
        "the_value_itself",
        "equals_true",
    ),
    (
        "IDIOM-004",
        0,
        "`== 1` is allowed.",
        "equal_to_a_number",
        "equals_true",
    ),
    (
        "IDIOM-004",
        0,
        "A comparison of two names is allowed.",
        "two_names",
        "equals_none",
    ),
    (
        "IDIOM-004",
        0,
        "`== None` fails.",
        "is_none",
        "equals_none",
    ),
    (
        "IDIOM-004",
        0,
        "`!= None` fails.",
        "is_none",
        "not_equal_none",
    ),
    (
        "IDIOM-004",
        0,
        "`== True` fails.",
        "is_none",
        "equals_true",
    ),
    (
        "IDIOM-004",
        0,
        "`== False` fails.",
        "is_none",
        "equals_false",
    ),
    (
        "IDIOM-004",
        0,
        "`is True` fails.",
        "is_none",
        "is_true",
    ),
    (
        "IDIOM-004",
        0,
        "`is False` fails.",
        "is_none",
        "is_false",
    ),
    (
        "IDIOM-004",
        0,
        "`is not True` fails.",
        "is_none",
        "is_not_true",
    ),
    (
        "IDIOM-004",
        0,
        "`None == a` fails.",
        "is_none",
        "none_on_the_left",
    ),
    (
        "IDIOM-004",
        0,
        "A comparison in a chain fails.",
        "is_none",
        "in_a_chain",
    ),
]
