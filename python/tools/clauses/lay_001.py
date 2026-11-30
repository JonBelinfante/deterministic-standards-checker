# python-kind: library
"""The clauses of LAY-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-001",
        0,
        "The file is UTF-8, with any character of the language.",
        "utf8_text",
        "latin_1_text",
    ),
    (
        "LAY-001",
        0,
        "An empty file has nothing to decode.",
        "empty_file",
        "invalid_byte",
    ),
    (
        "LAY-001",
        0,
        "A byte order mark fails, at line 1.",
        "utf8_text",
        "byte_order_mark",
    ),
    (
        "LAY-001",
        0,
        "An invalid byte fails, at its line and column.",
        "utf8_text",
        "invalid_byte",
    ),
    (
        "LAY-001",
        0,
        "An invalid byte on line 1 fails at line 1.",
        "utf8_text",
        "invalid_byte_on_line_1",
    ),
    (
        "LAY-001",
        0,
        "UTF-16 is not UTF-8.",
        "utf8_text",
        "utf_16_text",
    ),
    (
        "LAY-001",
        0,
        "The column counts characters, not bytes.",
        "utf8_text",
        "invalid_byte_after_wide_characters",
    ),
    (
        "LAY-001",
        0,
        "Both faults are reported.",
        "utf8_text",
        "byte_order_mark_and_invalid_byte",
    ),
]
