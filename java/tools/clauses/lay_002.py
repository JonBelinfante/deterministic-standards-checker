# python-kind: library
"""The clauses of LAY-002, one for each statement."""

__all__ = ["CLAUSES"]

LAY_002 = "LAY-002"
LF_ONLY = "lf_only"
CRLF_EVERYWHERE = "crlf_everywhere"

CLAUSES = [
    (
        LAY_002,
        0,
        (
            "A file whose lines end in CR LF fails, once for each line, "
            "at the CR."
        ),
        LF_ONLY,
        CRLF_EVERYWHERE,
    ),
    (
        LAY_002,
        0,
        "A CR on its own ends a line, so it fails too.",
        LF_ONLY,
        "lone_cr_line_ends",
    ),
    (
        LAY_002,
        0,
        "One CR LF among LF line ends gives one finding, on its line.",
        LF_ONLY,
        "one_crlf_among_lf",
    ),
    (
        LAY_002,
        0,
        (
            "A final CR LF fails, at the CR on the last line "
            "(LAY-004 counts it as a newline)."
        ),
        LF_ONLY,
        "final_crlf_only",
    ),
    (
        LAY_002,
        0,
        "A line end written as an escape in a string is not a line end.",
        "line_end_escapes_in_string",
        CRLF_EVERYWHERE,
    ),
]
