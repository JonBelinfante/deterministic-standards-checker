# python-kind: library
"""The clauses of LAY-004, one for each statement."""

__all__ = ["CLAUSES"]

LAY_004 = "LAY-004"
CLEAN = "clean"
A_TRAILING_SPACE = "a_trailing_space"

CLAUSES = [
    (
        LAY_004,
        0,
        "A line does not end with a space.",
        CLEAN,
        A_TRAILING_SPACE,
    ),
    (
        LAY_004,
        0,
        "A line does not end with a tab.",
        CLEAN,
        "a_trailing_tab",
    ),
    (
        LAY_004,
        0,
        "A blank line has no spaces.",
        CLEAN,
        "a_blank_line_with_spaces",
    ),
    (
        LAY_004,
        0,
        "White space inside a line is allowed.",
        "space_inside_a_line",
        A_TRAILING_SPACE,
    ),
    (
        LAY_004,
        0,
        "White space at the end of a line in a string fails too.",
        CLEAN,
        "a_trailing_space_in_a_string",
    ),
    (
        LAY_004,
        0,
        "Every line with trailing white space is reported.",
        CLEAN,
        "every_line_is_reported",
    ),
    (
        LAY_004,
        0,
        "The file ends with a newline.",
        CLEAN,
        "no_final_newline",
    ),
    (
        LAY_004,
        0,
        (
            "The file ends with one newline, and no blank line after "
            "it."
        ),
        CLEAN,
        "two_final_newlines",
    ),
    (
        LAY_004,
        0,
        "Many blank lines at the end are reported once.",
        CLEAN,
        "many_final_newlines",
    ),
    (
        LAY_004,
        0,
        "A file of blank lines fails.",
        CLEAN,
        "only_newlines",
    ),
    (
        LAY_004,
        0,
        "An empty file has nothing to end.",
        "empty_file",
        "no_final_newline",
    ),
    (
        LAY_004,
        0,
        "Both faults of the last line are reported.",
        CLEAN,
        "a_space_and_no_final_newline",
    ),
    (
        LAY_004,
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        A_TRAILING_SPACE,
    ),
]
