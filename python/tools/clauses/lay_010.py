# python-kind: library
"""The clauses of LAY-010, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-010",
        0,
        "Brackets continue a line.",
        "brackets_continue_a_line",
        "a_continued_sum",
    ),
    (
        "LAY-010",
        0,
        "A backslash continuation in a sum fails.",
        "brackets_continue_a_line",
        "a_continued_sum",
    ),
    (
        "LAY-010",
        0,
        "A backslash continuation in a `with` fails.",
        "brackets_continue_a_line",
        "a_continued_with",
    ),
    (
        "LAY-010",
        0,
        "A backslash continuation in an `assert` fails.",
        "brackets_continue_a_line",
        "a_continued_assert",
    ),
    (
        "LAY-010",
        0,
        "A backslash after the end of a string fails.",
        "brackets_continue_a_line",
        "a_continued_after_a_string",
    ),
    (
        "LAY-010",
        0,
        "A backslash continuation in an import fails.",
        "brackets_continue_a_line",
        "a_continued_import",
    ),
    (
        "LAY-010",
        0,
        "A backslash continuation in a condition fails.",
        "brackets_continue_a_line",
        "a_continued_condition",
    ),
    (
        "LAY-010",
        0,
        "A backslash at the end of a comment is text.",
        "a_backslash_in_a_comment",
        "a_continued_sum",
    ),
    (
        "LAY-010",
        0,
        (
            "A backslash at the end of a line inside a string is "
            "text."
        ),
        "a_backslash_inside_a_string",
        "a_continued_sum",
    ),
    (
        "LAY-010",
        0,
        "An escaped backslash at the end of a string is text.",
        "an_escaped_backslash_in_a_string",
        "a_continued_sum",
    ),
    (
        "LAY-010",
        0,
        "Every continuation is reported.",
        "brackets_continue_a_line",
        "every_continuation_is_reported",
    ),
]
