# python-kind: library
"""The clauses of LAY-008, one for each statement."""

__all__ = ["CLAUSES"]

LAY_008 = "LAY-008"
ASCII_ONLY = "ascii_only"
A_CYRILLIC_A = "a_cyrillic_a"

CLAUSES = [
    (
        LAY_008,
        0,
        "ASCII text has nothing to report.",
        ASCII_ONLY,
        A_CYRILLIC_A,
    ),
    (
        LAY_008,
        0,
        "Other non-ASCII text is allowed.",
        "other_non_ascii_text",
        A_CYRILLIC_A,
    ),
    (
        LAY_008,
        0,
        "A Cyrillic letter that looks like `a` fails.",
        ASCII_ONLY,
        A_CYRILLIC_A,
    ),
    (
        LAY_008,
        0,
        "A Cyrillic capital that looks like `O` fails.",
        ASCII_ONLY,
        "a_cyrillic_capital_o",
    ),
    (
        LAY_008,
        0,
        "A Cyrillic letter that looks like `e` fails.",
        ASCII_ONLY,
        "a_cyrillic_e",
    ),
    (
        LAY_008,
        0,
        "A Cyrillic letter that looks like `p` fails.",
        ASCII_ONLY,
        "a_cyrillic_p",
    ),
    (
        LAY_008,
        0,
        "A Greek omicron fails.",
        ASCII_ONLY,
        "a_greek_omicron",
    ),
    (
        LAY_008,
        0,
        "A Greek capital alpha fails.",
        ASCII_ONLY,
        "a_greek_capital_alpha",
    ),
    (
        LAY_008,
        0,
        "A Greek capital beta fails.",
        ASCII_ONLY,
        "a_greek_capital_beta",
    ),
    (
        LAY_008,
        0,
        "A curly double quote fails.",
        ASCII_ONLY,
        "a_curly_double_quote",
    ),
    (
        LAY_008,
        0,
        "A closing curly double quote fails.",
        ASCII_ONLY,
        "a_closing_curly_double_quote",
    ),
    (
        LAY_008,
        0,
        "A curly single quote fails.",
        ASCII_ONLY,
        "a_curly_single_quote",
    ),
    (
        LAY_008,
        0,
        "A curly apostrophe fails.",
        ASCII_ONLY,
        "a_curly_apostrophe",
    ),
    (
        LAY_008,
        0,
        "An en dash fails.",
        ASCII_ONLY,
        "an_en_dash",
    ),
    (
        LAY_008,
        0,
        "An em dash fails.",
        ASCII_ONLY,
        "an_em_dash",
    ),
    (
        LAY_008,
        0,
        "A minus sign fails.",
        ASCII_ONLY,
        "a_minus_sign",
    ),
    (
        LAY_008,
        0,
        "An ellipsis character fails.",
        ASCII_ONLY,
        "an_ellipsis_character",
    ),
    (
        LAY_008,
        0,
        "A prime fails.",
        ASCII_ONLY,
        "a_prime",
    ),
    (
        LAY_008,
        0,
        "A confusable character in a comment fails.",
        ASCII_ONLY,
        "in_a_comment",
    ),
    (
        LAY_008,
        0,
        "A confusable character in a docstring fails.",
        ASCII_ONLY,
        "in_a_docstring",
    ),
    (
        LAY_008,
        0,
        "A confusable character in a name fails.",
        ASCII_ONLY,
        "in_a_name",
    ),
    (
        LAY_008,
        0,
        "Two on one line are one finding.",
        ASCII_ONLY,
        "two_on_one_line_are_one_finding",
    ),
    (
        LAY_008,
        0,
        "Each line with one is reported.",
        ASCII_ONLY,
        "each_line_is_reported",
    ),
    (
        LAY_008,
        0,
        (
            "A word in another script fails where its letters look "
            "like ASCII."
        ),
        "other_non_ascii_text",
        "a_russian_word",
    ),
]
