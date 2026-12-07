# python-kind: library
"""The clauses of LAY-001, one for each statement."""

__all__ = ["CLAUSES"]

LAY_001 = "LAY-001"
UTF8_TEXT = "utf8_text"

CLAUSES = [
    (
        LAY_001,
        0,
        "The file is UTF-8, with any character of the language.",
        UTF8_TEXT,
        "latin_1_text",
    ),
    (
        LAY_001,
        0,
        "An empty file has nothing to decode.",
        "empty_file",
        "invalid_byte",
    ),
    (
        LAY_001,
        0,
        "A byte order mark fails, at line 1.",
        UTF8_TEXT,
        "byte_order_mark",
    ),
    (
        LAY_001,
        0,
        "An invalid byte fails, at its line and column.",
        UTF8_TEXT,
        "invalid_byte",
    ),
    (
        LAY_001,
        0,
        "An invalid byte on line 1 fails at line 1.",
        UTF8_TEXT,
        "invalid_byte_on_line_1",
    ),
    (
        LAY_001,
        0,
        "UTF-16 is not UTF-8.",
        UTF8_TEXT,
        "utf_16_text",
    ),
    (
        LAY_001,
        0,
        "The column counts characters, not bytes.",
        UTF8_TEXT,
        "invalid_byte_after_wide_characters",
    ),
    (
        LAY_001,
        0,
        "Both faults are reported.",
        UTF8_TEXT,
        "byte_order_mark_and_invalid_byte",
    ),
]
