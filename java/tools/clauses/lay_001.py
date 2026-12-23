# python-kind: library
"""The clauses of LAY-001, one for each statement."""

__all__ = ["CLAUSES"]

LAY_001 = "LAY-001"
VALID_UTF8 = "utf8_with_non_ascii"
BYTE_ORDER_MARK = "byte_order_mark"

CLAUSES = [
    (
        LAY_001,
        0,
        "A file that is not valid UTF-8 fails, at line 1 column 1.",
        VALID_UTF8,
        "invalid_utf8",
    ),
    (
        LAY_001,
        0,
        "A byte order mark at the start of the file fails, at 1:1.",
        VALID_UTF8,
        BYTE_ORDER_MARK,
    ),
    (
        LAY_001,
        0,
        "Once per file: two invalid bytes give one finding.",
        VALID_UTF8,
        "two_invalid_bytes",
    ),
    (
        LAY_001,
        0,
        (
            "The bytes are judged whether or not the file parses: a bad "
            "byte in a file with a syntax error still gives 1:1."
        ),
        VALID_UTF8,
        "invalid_utf8_and_syntax_error",
    ),
    (
        LAY_001,
        0,
        (
            "A Unicode escape for U+FEFF written in a string is text, "
            "not a byte order mark."
        ),
        "bom_escape_in_string",
        BYTE_ORDER_MARK,
    ),
]
