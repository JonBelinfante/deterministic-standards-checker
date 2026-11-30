# python-kind: library
"""The clauses of STRUCT-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-005",
        0,
        (
            "A file of 500 lines passes and a file of 501 lines "
            "fails."
        ),
        "500_lines",
        "501_lines",
    ),
    (
        "STRUCT-005",
        0,
        "A last line with no line ending counts as a line.",
        "500_lines_with_no_final_newline",
        "501_lines_with_no_final_newline",
    ),
    (
        "STRUCT-005",
        0,
        "Blank lines count.",
        "500_lines",
        "blank_lines_count",
    ),
    (
        "STRUCT-005",
        0,
        "A test is judged like a library.",
        "500_lines",
        "a_test_is_judged_too",
    ),
    (
        "STRUCT-005",
        0,
        "A script is judged like a library.",
        "500_lines",
        "a_script_is_judged_too",
    ),
    (
        "STRUCT-005",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "501_lines",
    ),
]
