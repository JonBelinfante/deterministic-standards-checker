# python-kind: library
"""The clauses of FILE-005."""

__all__ = ["CLAUSES"]

FILE_005 = "FILE-005"

ONE_BLANK_LINE = "one_blank_line"
TWO_BLANK_LINES = "two_blank_lines"

CLAUSES = [
    (
        FILE_005,
        0,
        "One blank line between two blocks passes; two blank lines in a "
        "row fail, at column 1 of the second.",
        ONE_BLANK_LINE,
        TWO_BLANK_LINES,
    ),
    (
        FILE_005,
        0,
        "A run of three or more blank lines is reported once.",
        ONE_BLANK_LINE,
        "three_blank_lines",
    ),
    (
        FILE_005,
        0,
        "Each run of blank lines is reported on its own.",
        ONE_BLANK_LINE,
        "two_runs",
    ),
    (
        FILE_005,
        0,
        "A line of only spaces or tabs is blank.",
        ONE_BLANK_LINE,
        "blank_line_with_spaces",
    ),
    (
        FILE_005,
        0,
        "A blank line of only a tab, and one of a space and a tab, are "
        "blank.",
        ONE_BLANK_LINE,
        "blank_line_with_tab",
    ),
    (
        FILE_005,
        0,
        "A line ending in CR LF is blank when nothing but white space "
        "comes before the CR.",
        ONE_BLANK_LINE,
        "crlf_blank_lines",
    ),
    (
        FILE_005,
        0,
        "Blank lines at the start of the file are judged.",
        ONE_BLANK_LINE,
        "blank_lines_at_start",
    ),
    (
        FILE_005,
        0,
        "Blank lines inside the content of a backtick fence are not "
        "judged; those outside it are.",
        "blank_lines_in_fence",
        "blank_lines_after_fence",
    ),
    (
        FILE_005,
        0,
        "Blank lines inside a tilde fence are not judged.",
        "blank_lines_in_tilde_fence",
        TWO_BLANK_LINES,
    ),
    (
        FILE_005,
        0,
        "Blank lines inside a fence in a list item are not judged.",
        "blank_lines_in_fence_in_list",
        TWO_BLANK_LINES,
    ),
    (
        FILE_005,
        0,
        "Blank lines in a fence with no closing fence are not judged.",
        "blank_lines_in_unclosed_fence",
        TWO_BLANK_LINES,
    ),
    (
        FILE_005,
        0,
        "Blank lines at the end of the file are FILE-004's: FILE-005 "
        "does not report them.",
        "blank_lines_at_end",
        TWO_BLANK_LINES,
    ),
    (
        FILE_005,
        0,
        "A file of blank lines only has nothing before them to judge.",
        "blank_lines_only",
        TWO_BLANK_LINES,
    ),
    (
        FILE_005,
        0,
        "The lines of YAML front matter are not judged; blank lines "
        "after it are.",
        "front_matter_blank_lines",
        "blank_lines_after_front_matter",
    ),
    (
        FILE_005,
        0,
        "A file that is not UTF-8 is not judged by FILE-005 (FILE-001 "
        "text, A7).",
        "not_utf8_blank_lines",
        TWO_BLANK_LINES,
    ),
]
