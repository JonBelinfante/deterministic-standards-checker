# python-kind: library
"""The clauses of IDIOM-004, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_004 = "IDIOM-004"
IS_NONE = "is_none"
EQUALS_NONE = "equals_none"
EQUALS_TRUE = "equals_true"

CLAUSES = [
    (
        IDIOM_004,
        0,
        "`is None` is allowed.",
        IS_NONE,
        EQUALS_NONE,
    ),
    (
        IDIOM_004,
        0,
        "`is not None` is allowed.",
        "is_not_none",
        EQUALS_NONE,
    ),
    (
        IDIOM_004,
        0,
        "The value itself is allowed.",
        "the_value_itself",
        EQUALS_TRUE,
    ),
    (
        IDIOM_004,
        0,
        "`== 1` is allowed.",
        "equal_to_a_number",
        EQUALS_TRUE,
    ),
    (
        IDIOM_004,
        0,
        "A comparison of two names is allowed.",
        "two_names",
        EQUALS_NONE,
    ),
    (
        IDIOM_004,
        0,
        "`== None` fails.",
        IS_NONE,
        EQUALS_NONE,
    ),
    (
        IDIOM_004,
        0,
        "`!= None` fails.",
        IS_NONE,
        "not_equal_none",
    ),
    (
        IDIOM_004,
        0,
        "`== True` fails.",
        IS_NONE,
        EQUALS_TRUE,
    ),
    (
        IDIOM_004,
        0,
        "`== False` fails.",
        IS_NONE,
        "equals_false",
    ),
    (
        IDIOM_004,
        0,
        "`is True` fails.",
        IS_NONE,
        "is_true",
    ),
    (
        IDIOM_004,
        0,
        "`is False` fails.",
        IS_NONE,
        "is_false",
    ),
    (
        IDIOM_004,
        0,
        "`is not True` fails.",
        IS_NONE,
        "is_not_true",
    ),
    (
        IDIOM_004,
        0,
        "`None == a` fails.",
        IS_NONE,
        "none_on_the_left",
    ),
    (
        IDIOM_004,
        0,
        "A comparison in a chain fails.",
        IS_NONE,
        "in_a_chain",
    ),
]
