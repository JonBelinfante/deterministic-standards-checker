# python-kind: library
"""The clauses of IDIOM-014, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-014",
        0,
        "`is None` is allowed.",
        "is_none",
        "is_a_string",
    ),
    (
        "IDIOM-014",
        0,
        "`is True` is allowed.",
        "is_true",
        "is_a_string",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a name is allowed.",
        "is_a_name",
        "is_a_string",
    ),
    (
        "IDIOM-014",
        0,
        "`==` with a literal is allowed.",
        "equals_a_literal",
        "is_a_string",
    ),
    (
        "IDIOM-014",
        0,
        "`is ...` is allowed.",
        "is_ellipsis",
        "is_a_string",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a string fails.",
        "is_none",
        "is_a_string",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a number fails.",
        "is_none",
        "is_a_number",
    ),
    (
        "IDIOM-014",
        0,
        "`is not` with a number fails.",
        "is_none",
        "is_not_a_number",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a negative number fails.",
        "is_none",
        "is_a_negative_number",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a tuple fails.",
        "is_none",
        "is_a_tuple",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a list fails.",
        "is_none",
        "is_a_list",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with a dict fails.",
        "is_none",
        "is_a_dict",
    ),
    (
        "IDIOM-014",
        0,
        "A literal on the left fails.",
        "is_none",
        "literal_first",
    ),
    (
        "IDIOM-014",
        0,
        "`is` with bytes fails.",
        "is_none",
        "is_bytes",
    ),
]
