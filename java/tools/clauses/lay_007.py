# python-kind: library
"""The clauses of LAY-007, one for each statement.

A Unicode escape that is not inside a string, character or text-block
literal is a finding, at its backslash. Each such escape is one
finding.
"""

__all__ = ["CLAUSES"]

LAY_007 = "LAY-007"
IN_STRING = "escape_in_string"
IN_LINE_COMMENT = "escape_in_line_comment"

CLAUSES = [
    (
        LAY_007,
        0,
        (
            "A Unicode escape inside a string literal passes; one in a "
            "line comment fails, at its backslash."
        ),
        IN_STRING,
        IN_LINE_COMMENT,
    ),
    (
        LAY_007,
        0,
        "A Unicode escape inside a character literal passes.",
        "escape_in_char",
        IN_LINE_COMMENT,
    ),
    (
        LAY_007,
        0,
        "A Unicode escape inside a text block passes.",
        "escape_in_text_block",
        IN_LINE_COMMENT,
    ),
    (
        LAY_007,
        0,
        "A Unicode escape in a block comment fails.",
        IN_STRING,
        "escape_in_block_comment",
    ),
    (
        LAY_007,
        0,
        "A Unicode escape in a Javadoc comment fails.",
        IN_STRING,
        "escape_in_javadoc",
    ),
    (
        LAY_007,
        0,
        "A Unicode escape in an identifier fails.",
        IN_STRING,
        "escape_in_identifier",
    ),
    (
        LAY_007,
        0,
        "A Unicode escape that spells part of a keyword fails.",
        IN_STRING,
        "escape_spells_keyword",
    ),
    (
        LAY_007,
        0,
        "Once per fault: two escapes on one line give two findings.",
        IN_STRING,
        "two_escapes_one_line",
    ),
    (
        LAY_007,
        0,
        (
            "An escape in a string and an escape in a comment on one "
            "line give one finding, at the one in the comment."
        ),
        IN_STRING,
        "string_and_comment_on_one_line",
    ),
    (
        LAY_007,
        0,
        (
            "A backslash that follows another backslash does not begin "
            "an escape."
        ),
        "backslash_pair_is_not_an_escape",
        IN_LINE_COMMENT,
    ),
    (
        LAY_007,
        0,
        (
            "An escape that is the last character of a file with no "
            "final newline is judged too."
        ),
        IN_STRING,
        "last_character_is_an_escape",
    ),
    (
        LAY_007,
        0,
        (
            "A string literal whose opening quote is written as an "
            "escape fails, at the escape: it is not inside the literal."
        ),
        IN_STRING,
        "escape_opens_a_string",
    ),
    (
        LAY_007,
        0,
        (
            "A string literal whose closing quote is written as an "
            "escape fails, at the escape."
        ),
        IN_STRING,
        "escape_closes_a_string",
    ),
    (
        LAY_007,
        0,
        (
            "An escape outside a literal that comes before a later "
            "string literal fails, at the escape."
        ),
        IN_STRING,
        "escape_before_a_string",
    ),
    (
        LAY_007,
        0,
        "A plain escape in the second of two string literals passes.",
        "escape_in_second_string",
        IN_LINE_COMMENT,
    ),
    (
        LAY_007,
        0,
        "A file with no valid kind line is judged too.",
        IN_STRING,
        "no_kind_line_escape_in_comment",
    ),
    (
        LAY_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        IN_LINE_COMMENT,
    ),
]
