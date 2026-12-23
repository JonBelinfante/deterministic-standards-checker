# python-kind: library
"""The clauses of STRUCT-010, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_010 = "STRUCT-010"
AT_THE_LIMIT = "at_the_limit"
ONE_BEYOND = "one_beyond_the_limit"

CLAUSES = [
    (
        STRUCT_010,
        0,
        (
            "A file of 500 lines conforms; one of 501 lines fails, "
            "at line 1 column 1."
        ),
        AT_THE_LIMIT,
        ONE_BEYOND,
    ),
    (
        STRUCT_010,
        0,
        "Blank lines count: a file of mostly blank lines is too long.",
        AT_THE_LIMIT,
        "blank_lines_count",
    ),
    (
        STRUCT_010,
        0,
        "Comment lines count: a file of mostly comments is too long.",
        AT_THE_LIMIT,
        "comment_lines_count",
    ),
    (
        STRUCT_010,
        0,
        "The last line counts when it has no line end.",
        "last_line_without_line_end_at_the_limit",
        "last_line_without_line_end",
    ),
    (
        STRUCT_010,
        0,
        "The line end of the last line does not start another line.",
        AT_THE_LIMIT,
        ONE_BEYOND,
    ),
    (
        STRUCT_010,
        0,
        "Once per file: a file far beyond the limit gives one finding.",
        AT_THE_LIMIT,
        "blank_lines_count",
    ),
    (
        STRUCT_010,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        ONE_BEYOND,
    ),
]
