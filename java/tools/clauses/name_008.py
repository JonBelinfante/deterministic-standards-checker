# python-kind: library
"""The clauses of NAME-008, one for each statement.

An identifier may hold only ASCII letters, digits and `_`. A `$` or a
non-ASCII character in an identifier is a finding. The position table
names no row for NAME-008, so the default for a declaration applies:
the name token, once for each badly named declaration. Columns count
code points, not bytes.

An identifier written with a Unicode escape is judged after the escape
is translated, as the compiler reads it, so `caf\\u00e9` fails here
(LAY-007 judges the escape as well; its finding is not listed here).

Open points, not sampled: whether a use of an identifier is judged as
well as its declaration (every sample declares each bad name once and
never uses it); whether an identifier with two bad characters is one
finding or two (every bad name has one); and how a non-ASCII character
that Java does not accept in an identifier is judged.
"""

__all__ = ["CLAUSES"]

NAME_008 = "NAME-008"
ASCII_IDENTIFIERS = "ascii_identifiers"
DOLLAR_IN_FIELD = "dollar_in_field"
NON_ASCII_LETTER = "non_ascii_letter"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_008,
        0,
        (
            "An identifier of ASCII letters, digits and underscores "
            "passes; a non-ASCII letter in an identifier fails, at the "
            "name token."
        ),
        ASCII_IDENTIFIERS,
        NON_ASCII_LETTER,
    ),
    (
        NAME_008,
        0,
        "A `$` inside an identifier fails.",
        ASCII_IDENTIFIERS,
        DOLLAR_IN_FIELD,
    ),
    (
        NAME_008,
        0,
        "A `$` at the start of an identifier fails.",
        ASCII_IDENTIFIERS,
        "leading_dollar",
    ),
    (
        NAME_008,
        0,
        "A `$` in the name of a type fails.",
        ASCII_IDENTIFIERS,
        "dollar_in_type",
    ),
    (
        NAME_008,
        0,
        "A non-ASCII letter that looks like an ASCII one fails.",
        ASCII_IDENTIFIERS,
        "look_alike_letter",
    ),
    (
        NAME_008,
        0,
        "A non-ASCII digit fails: only the ASCII digits are allowed.",
        ASCII_IDENTIFIERS,
        "non_ascii_digit",
    ),
    (
        NAME_008,
        0,
        "The name of a method is an identifier and is judged.",
        ASCII_IDENTIFIERS,
        "non_ascii_method",
    ),
    (
        NAME_008,
        0,
        "The name of a parameter is an identifier and is judged.",
        ASCII_IDENTIFIERS,
        "non_ascii_parameter",
    ),
    (
        NAME_008,
        0,
        "The name of a local variable is an identifier and is judged.",
        ASCII_IDENTIFIERS,
        "non_ascii_local",
    ),
    (
        NAME_008,
        0,
        "The name of a type variable is an identifier and is judged.",
        ASCII_IDENTIFIERS,
        "non_ascii_type_variable",
    ),
    (
        NAME_008,
        0,
        "The name of an enum constant is an identifier and is judged.",
        ASCII_IDENTIFIERS,
        "non_ascii_enum_constant",
    ),
    (
        NAME_008,
        0,
        "Once per fault: each bad identifier is a finding.",
        ASCII_IDENTIFIERS,
        "two_bad_identifiers",
    ),
    (
        NAME_008,
        0,
        (
            "Columns count code points: two bad identifiers on one line "
            "are two findings, the second after a non-ASCII character."
        ),
        ASCII_IDENTIFIERS,
        "same_line_code_points",
    ),
    (
        NAME_008,
        0,
        (
            "A `$` or a non-ASCII character in a comment, a string, a "
            "character literal or a text block is not in an identifier."
        ),
        "non_ascii_in_literals_and_comments",
        NON_ASCII_LETTER,
    ),
    (
        NAME_008,
        0,
        (
            "An identifier is judged after its Unicode escapes are "
            "translated: an escape of a non-ASCII letter fails."
        ),
        ASCII_IDENTIFIERS,
        "unicode_escape_in_identifier",
    ),
    (
        NAME_008,
        0,
        "A file with no valid kind line is judged too.",
        ASCII_IDENTIFIERS,
        "no_kind_line",
    ),
    (
        NAME_008,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        DOLLAR_IN_FIELD,
    ),
]
