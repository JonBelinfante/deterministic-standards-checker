# python-kind: library
"""The clauses of LAY-002, one for each statement."""

__all__ = ["CLAUSES"]

LAY_002 = "LAY-002"
LF = "lf"
CRLF = "crlf"

CLAUSES = [
    (
        LAY_002,
        0,
        "A line that ends in LF is allowed.",
        LF,
        CRLF,
    ),
    (
        LAY_002,
        0,
        (
            "A last line with no line ending is not a fault of this "
            "rule."
        ),
        "no_line_ending_at_all",
        CRLF,
    ),
    (
        LAY_002,
        0,
        "A line that ends in CR and LF fails, at the CR.",
        LF,
        CRLF,
    ),
    (
        LAY_002,
        0,
        "A line that ends in a lone CR fails.",
        LF,
        "lone_cr",
    ),
    (
        LAY_002,
        0,
        "Only the first line with a CR is reported.",
        LF,
        "crlf_after_lf_lines",
    ),
    (
        LAY_002,
        0,
        "A byte order mark does not move the column.",
        LF,
        "crlf_after_a_byte_order_mark",
    ),
    (
        LAY_002,
        0,
        "The column counts characters.",
        LF,
        "crlf_after_wide_characters",
    ),
    (
        LAY_002,
        0,
        "Bytes that are not text are judged for line endings too.",
        LF,
        "crlf_in_bytes_that_are_not_text",
    ),
]
