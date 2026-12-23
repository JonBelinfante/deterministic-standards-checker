# python-kind: library
"""The clauses of LAY-004, one for each statement."""

__all__ = ["CLAUSES"]

LAY_004 = "LAY-004"
ONE_FINAL_NEWLINE = "one_final_newline"

CLAUSES = [
    (
        LAY_004,
        0,
        "A line with trailing white space fails, at its first column.",
        ONE_FINAL_NEWLINE,
        "trailing_space",
    ),
    (
        LAY_004,
        0,
        "Once per line: several trailing spaces give one finding.",
        ONE_FINAL_NEWLINE,
        "trailing_spaces_several",
    ),
    (
        LAY_004,
        0,
        "A line of only spaces has trailing white space, at column 1.",
        ONE_FINAL_NEWLINE,
        "whitespace_only_line",
    ),
    (
        LAY_004,
        0,
        "A comment line with trailing white space fails.",
        ONE_FINAL_NEWLINE,
        "trailing_space_in_comment",
    ),
    (
        LAY_004,
        0,
        (
            "A text block line with trailing white space fails; "
            "`\\s` is the way to keep a space there."
        ),
        "space_escape_in_text_block",
        "trailing_space_in_text_block",
    ),
    (
        LAY_004,
        0,
        "Each line with trailing white space gives its own finding.",
        ONE_FINAL_NEWLINE,
        "trailing_space_on_two_lines",
    ),
    (
        LAY_004,
        0,
        (
            "The file ends with a newline: a missing final newline "
            "fails, on the last line, after its last character."
        ),
        ONE_FINAL_NEWLINE,
        "missing_final_newline",
    ),
    (
        LAY_004,
        0,
        (
            "The file ends with exactly one newline: a doubled final "
            "newline fails, on the last (empty) line, at column 1."
        ),
        ONE_FINAL_NEWLINE,
        "doubled_final_newline",
    ),
]
