# python-kind: library
"""The clauses of STRUCT-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "STRUCT-001",
        0,
        "A file that has a syntax error fails, at line 1.",
        "parses",
        "syntax_error",
    ),
    (
        "STRUCT-001",
        0,
        "A file that nests brackets deeper than 100 levels fails.",
        "brackets_at_the_limit",
        "brackets_beyond_the_limit",
    ),
    (
        "STRUCT-001",
        0,
        (
            "A file with an integer literal of more than 4,000 digits "
            "fails."
        ),
        "digits_at_the_limit",
        "digits_beyond_the_limit",
    ),
    (
        "STRUCT-001",
        0,
        "A file with a null byte fails, at the line of the byte.",
        "parses",
        "null_byte",
    ),
    (
        "STRUCT-001",
        0,
        (
            "A file with a form newer than 3.12 is judged by "
            "STRUCT-002 and not here."
        ),
        "newer_form",
        "syntax_error",
    ),
    (
        "STRUCT-001",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "syntax_error",
    ),
]
