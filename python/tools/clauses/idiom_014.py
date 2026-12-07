# python-kind: library
"""The clauses of IDIOM-014, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_014 = "IDIOM-014"
IS_NONE = "is_none"
IS_A_STRING = "is_a_string"

CLAUSES = [
    (
        IDIOM_014,
        0,
        "`is None` is allowed.",
        IS_NONE,
        IS_A_STRING,
    ),
    (
        IDIOM_014,
        0,
        "`is True` is allowed.",
        "is_true",
        IS_A_STRING,
    ),
    (
        IDIOM_014,
        0,
        "`is` with a name is allowed.",
        "is_a_name",
        IS_A_STRING,
    ),
    (
        IDIOM_014,
        0,
        "`==` with a literal is allowed.",
        "equals_a_literal",
        IS_A_STRING,
    ),
    (
        IDIOM_014,
        0,
        "`is ...` is allowed.",
        "is_ellipsis",
        IS_A_STRING,
    ),
    (
        IDIOM_014,
        0,
        "`is` with a string fails.",
        IS_NONE,
        IS_A_STRING,
    ),
    (
        IDIOM_014,
        0,
        "`is` with a number fails.",
        IS_NONE,
        "is_a_number",
    ),
    (
        IDIOM_014,
        0,
        "`is not` with a number fails.",
        IS_NONE,
        "is_not_a_number",
    ),
    (
        IDIOM_014,
        0,
        "`is` with a negative number fails.",
        IS_NONE,
        "is_a_negative_number",
    ),
    (
        IDIOM_014,
        0,
        "`is` with a tuple fails.",
        IS_NONE,
        "is_a_tuple",
    ),
    (
        IDIOM_014,
        0,
        "`is` with a list fails.",
        IS_NONE,
        "is_a_list",
    ),
    (
        IDIOM_014,
        0,
        "`is` with a dict fails.",
        IS_NONE,
        "is_a_dict",
    ),
    (
        IDIOM_014,
        0,
        "A literal on the left fails.",
        IS_NONE,
        "literal_first",
    ),
    (
        IDIOM_014,
        0,
        "`is` with bytes fails.",
        IS_NONE,
        "is_bytes",
    ),
]
