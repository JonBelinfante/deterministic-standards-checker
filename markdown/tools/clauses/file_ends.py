# python-kind: library
"""The clauses of FILE-004.

The FILE-001 text says how the other rules treat a byte order mark and a
file that is not UTF-8. Those clauses are listed under FILE-002,
FILE-003 and FILE-004, because their samples can show only those rules'
findings.
"""

__all__ = ["CLAUSES"]

FILE_004 = "FILE-004"


CLEAN = "clean"
EMPTY = "empty"

TRAILING_SPACE = "trailing_space"

CLAUSES = [
    (
        FILE_004,
        0,
        "Only U+0020 and tab are trailing white space: U+00A0 "
        "passes (Jon, 17 Dec).",
        "nbsp_at_end",
        TRAILING_SPACE,
    ),
    (
        FILE_004,
        0,
        "A line of a space then CR LF ends in a CR: no finding "
        "(C1; Jon, 17 Dec).",
        "space_before_crlf",
        TRAILING_SPACE,
    ),
    (
        FILE_004,
        0,
        "Two trailing spaces fail; a hard line break written as a "
        "backslash passes.",
        "backslash_break",
        "two_trailing_spaces",
    ),
    (
        FILE_004,
        0,
        "A trailing run of spaces and tabs is reported at its "
        "first character (C9).",
        CLEAN,
        "trailing_mixed_run",
    ),
    (
        FILE_004,
        0,
        "A line of only spaces fails at column 1; an empty line "
        "inside passes.",
        CLEAN,
        "space_only_line",
    ),
    (
        FILE_004,
        0,
        "A line inside a fenced code block is judged too.",
        CLEAN,
        "trailing_in_fenced_code",
    ),
    (
        FILE_004,
        0,
        "Once per line with trailing white space (C9).",
        CLEAN,
        "trailing_on_each_line",
    ),
    (FILE_004, 0, "The file ends with an LF.", CLEAN, "no_final_newline"),
    (
        FILE_004,
        0,
        "A missing final newline is at the column after the last "
        "line's end (C9).",
        CLEAN,
        "no_final_newline_last_line",
    ),
    (
        FILE_004,
        0,
        "The column counts code points (C2).",
        CLEAN,
        "no_final_newline_code_points",
    ),
    (
        FILE_004,
        0,
        "No blank line comes before the final LF.",
        CLEAN,
        "blank_line_at_end",
    ),
    (
        FILE_004,
        0,
        "Blank lines at the end are reported once, at column 1 of "
        "the first (C9).",
        CLEAN,
        "blank_lines_at_end",
    ),
    (
        FILE_004,
        0,
        "A last line of only spaces is blank and trailing: two "
        "findings (Jon, 17 Dec).",
        CLEAN,
        "space_only_last_line",
    ),
    (
        FILE_004,
        0,
        "A last line of only a tab is blank and trailing: two "
        "findings (Jon, 17 Dec).",
        CLEAN,
        "tab_only_last_line",
    ),
    (
        FILE_004,
        0,
        "A file of one line of spaces fails twice at 1:1 (C9; Jon, 17 Dec).",
        EMPTY,
        "space_only_file",
    ),
    (
        FILE_004,
        0,
        "A file of blank lines only fails once, at 1:1 (C9).",
        CLEAN,
        "only_blank_lines",
    ),
    (
        FILE_004,
        0,
        "An empty file passes; a file of one LF is not empty and "
        "fails at 1:1.",
        EMPTY,
        "only_newline",
    ),
    (
        FILE_004,
        0,
        "A last line with trailing white space and no final LF "
        "gives both (C9).",
        CLEAN,
        "both_faults",
    ),
    (
        FILE_004,
        0,
        "A byte order mark alone is an empty file; one then an LF "
        "fails at 1:1.",
        "bom_only",
        "bom_newline_only",
    ),
    (
        FILE_004,
        0,
        "A byte order mark is not counted in the column (C2).",
        CLEAN,
        "bom_no_final_newline",
    ),
    (
        FILE_004,
        0,
        "A file that is not UTF-8 is not judged by FILE-004 "
        "(FILE-001 text, A7).",
        "not_utf8_trailing",
        "utf8_both_faults",
    ),
    (
        FILE_004,
        0,
        "A last line of only CR LF is a blank line at the end; a text "
        "line ending in CR LF is not (Jon, 17 Dec).",
        "crlf_final_newline",
        "crlf_blank_line_at_end",
    ),
    (
        FILE_004,
        0,
        "Blank lines of CR LF at the end are reported once, at column 1 "
        "of the first (C9).",
        "crlf_final_newline",
        "crlf_blank_lines_at_end",
    ),
]
