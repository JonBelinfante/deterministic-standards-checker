# python-kind: library
"""The clauses of LAY-002, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-002",
        0,
        "A line that ends in LF is allowed.",
        "lf",
        "crlf",
    ),
    (
        "LAY-002",
        0,
        (
            "A last line with no line ending is not a fault of this "
            "rule."
        ),
        "no_line_ending_at_all",
        "crlf",
    ),
    (
        "LAY-002",
        0,
        "A line that ends in CR and LF fails, at the CR.",
        "lf",
        "crlf",
    ),
    (
        "LAY-002",
        0,
        "A line that ends in a lone CR fails.",
        "lf",
        "lone_cr",
    ),
    (
        "LAY-002",
        0,
        "Only the first line with a CR is reported.",
        "lf",
        "crlf_after_lf_lines",
    ),
    (
        "LAY-002",
        0,
        "A byte order mark does not move the column.",
        "lf",
        "crlf_after_a_byte_order_mark",
    ),
    (
        "LAY-002",
        0,
        "The column counts characters.",
        "lf",
        "crlf_after_wide_characters",
    ),
    (
        "LAY-002",
        0,
        "Bytes that are not text are judged for line endings too.",
        "lf",
        "crlf_in_bytes_that_are_not_text",
    ),
]
