# python-kind: library
"""The clauses of LAY-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-004",
        0,
        "A line does not end with a space.",
        "clean",
        "a_trailing_space",
    ),
    (
        "LAY-004",
        0,
        "A line does not end with a tab.",
        "clean",
        "a_trailing_tab",
    ),
    (
        "LAY-004",
        0,
        "A blank line has no spaces.",
        "clean",
        "a_blank_line_with_spaces",
    ),
    (
        "LAY-004",
        0,
        "White space inside a line is allowed.",
        "space_inside_a_line",
        "a_trailing_space",
    ),
    (
        "LAY-004",
        0,
        "White space at the end of a line in a string fails too.",
        "clean",
        "a_trailing_space_in_a_string",
    ),
    (
        "LAY-004",
        0,
        "Every line with trailing white space is reported.",
        "clean",
        "every_line_is_reported",
    ),
    (
        "LAY-004",
        0,
        "The file ends with a newline.",
        "clean",
        "no_final_newline",
    ),
    (
        "LAY-004",
        0,
        (
            "The file ends with one newline, and no blank line after "
            "it."
        ),
        "clean",
        "two_final_newlines",
    ),
    (
        "LAY-004",
        0,
        "Many blank lines at the end are reported once.",
        "clean",
        "many_final_newlines",
    ),
    (
        "LAY-004",
        0,
        "A file of blank lines fails.",
        "clean",
        "only_newlines",
    ),
    (
        "LAY-004",
        0,
        "An empty file has nothing to end.",
        "empty_file",
        "no_final_newline",
    ),
    (
        "LAY-004",
        0,
        "Both faults of the last line are reported.",
        "clean",
        "a_space_and_no_final_newline",
    ),
    (
        "LAY-004",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "a_trailing_space",
    ),
]
