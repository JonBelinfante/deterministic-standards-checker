# python-kind: library
"""The clauses of LAY-004, one for each statement."""

__all__ = ["CLAUSES"]

LAY_004 = "LAY-004"
ONE_FINAL_NEWLINE = "one_final_newline"

MISSING_FINAL_NEWLINE = "missing_final_newline"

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
        MISSING_FINAL_NEWLINE,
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
    (
        LAY_004,
        0,
        (
            "A doubled final newline fails also in the smallest file, "
            "of three lines, at the empty last line."
        ),
        ONE_FINAL_NEWLINE,
        "doubled_newline_three_lines",
    ),
    (
        LAY_004,
        0,
        (
            "A doubled final newline fails when the line end before "
            "the empty last line is CR LF."
        ),
        "final_crlf",
        "doubled_newline_after_crlf",
    ),
    (
        LAY_004,
        0,
        "White space includes a tab: a trailing tab fails, at the tab.",
        ONE_FINAL_NEWLINE,
        "trailing_tab",
    ),
    (
        LAY_004,
        0,
        "White space includes a form feed: a trailing one fails.",
        ONE_FINAL_NEWLINE,
        "trailing_form_feed",
    ),
    (
        LAY_004,
        0,
        "A no-break space (U+00A0) is not white space: trailing one passes.",
        "trailing_nbsp",
        "trailing_space",
    ),
    (
        LAY_004,
        0,
        "An empty file (zero bytes) passes.",
        "empty_file",
        MISSING_FINAL_NEWLINE,
    ),
    (
        LAY_004,
        0,
        (
            "A final CR LF counts as a final newline: LAY-004 says "
            "nothing (LAY-002 reports the CR)."
        ),
        "final_crlf",
        MISSING_FINAL_NEWLINE,
    ),
]
