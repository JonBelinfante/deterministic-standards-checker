# python-kind: library
"""The clauses of LAY-010, one for each statement.

An integer literal of type `long` that ends in a lower-case `l` is a
finding, at the first character of the literal. Each such literal is
one finding.
"""

__all__ = ["CLAUSES"]

LAY_010 = "LAY-010"
UPPER_CASE = "upper_case_l"
LOWER_CASE = "lower_case_l"

CLAUSES = [
    (
        LAY_010,
        0,
        (
            "A decimal literal that ends in an upper-case `L` passes; "
            "one that ends in `l` fails, at the literal."
        ),
        UPPER_CASE,
        LOWER_CASE,
    ),
    (
        LAY_010,
        0,
        "A hexadecimal literal that ends in `l` fails.",
        UPPER_CASE,
        "hex_literal",
    ),
    (
        LAY_010,
        0,
        "A binary literal that ends in `l` fails.",
        UPPER_CASE,
        "binary_literal",
    ),
    (
        LAY_010,
        0,
        "An octal literal that ends in `l` fails.",
        UPPER_CASE,
        "octal_literal",
    ),
    (
        LAY_010,
        0,
        "A literal with underscores that ends in `l` fails.",
        UPPER_CASE,
        "underscored_literal",
    ),
    (
        LAY_010,
        0,
        "The literal `0l`, of one digit, fails.",
        UPPER_CASE,
        "zero_literal",
    ),
    (
        LAY_010,
        0,
        "Once per fault: two literals on one line give two findings.",
        UPPER_CASE,
        "two_on_one_line",
    ),
    (
        LAY_010,
        0,
        "A literal in a call argument is judged too.",
        UPPER_CASE,
        "in_call_argument",
    ),
    (
        LAY_010,
        0,
        "An integer literal of type `int` has no suffix and passes.",
        "int_literals",
        LOWER_CASE,
    ),
    (
        LAY_010,
        0,
        "A letter `l` in an identifier is not a literal suffix.",
        "l_in_identifiers",
        LOWER_CASE,
    ),
    (
        LAY_010,
        0,
        (
            "A character literal, a string literal and a comment that "
            "look like a long literal are not one."
        ),
        "l_in_text",
        LOWER_CASE,
    ),
    (
        LAY_010,
        0,
        "A floating-point literal is not an integer literal.",
        "floating_point_suffixes",
        LOWER_CASE,
    ),
    (
        LAY_010,
        0,
        "A file with no valid kind line is judged too.",
        UPPER_CASE,
        "no_kind_line_lower_case_l",
    ),
    (
        LAY_010,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        LOWER_CASE,
    ),
]
