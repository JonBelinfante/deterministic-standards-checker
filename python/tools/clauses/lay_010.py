# python-kind: library
"""The clauses of LAY-010, one for each statement."""

__all__ = ["CLAUSES"]

LAY_010 = "LAY-010"
BRACKETS_CONTINUE_A_LINE = "brackets_continue_a_line"
A_CONTINUED_SUM = "a_continued_sum"

CLAUSES = [
    (
        LAY_010,
        0,
        "Brackets continue a line.",
        BRACKETS_CONTINUE_A_LINE,
        A_CONTINUED_SUM,
    ),
    (
        LAY_010,
        0,
        "A backslash continuation in a sum fails.",
        BRACKETS_CONTINUE_A_LINE,
        A_CONTINUED_SUM,
    ),
    (
        LAY_010,
        0,
        "A backslash continuation in a `with` fails.",
        BRACKETS_CONTINUE_A_LINE,
        "a_continued_with",
    ),
    (
        LAY_010,
        0,
        "A backslash continuation in an `assert` fails.",
        BRACKETS_CONTINUE_A_LINE,
        "a_continued_assert",
    ),
    (
        LAY_010,
        0,
        "A backslash after the end of a string fails.",
        BRACKETS_CONTINUE_A_LINE,
        "a_continued_after_a_string",
    ),
    (
        LAY_010,
        0,
        "A backslash continuation in an import fails.",
        BRACKETS_CONTINUE_A_LINE,
        "a_continued_import",
    ),
    (
        LAY_010,
        0,
        "A backslash continuation in a condition fails.",
        BRACKETS_CONTINUE_A_LINE,
        "a_continued_condition",
    ),
    (
        LAY_010,
        0,
        "A backslash at the end of a comment is text.",
        "a_backslash_in_a_comment",
        A_CONTINUED_SUM,
    ),
    (
        LAY_010,
        0,
        (
            "A backslash at the end of a line inside a string is "
            "text."
        ),
        "a_backslash_inside_a_string",
        A_CONTINUED_SUM,
    ),
    (
        LAY_010,
        0,
        "An escaped backslash at the end of a string is text.",
        "an_escaped_backslash_in_a_string",
        A_CONTINUED_SUM,
    ),
    (
        LAY_010,
        0,
        "Every continuation is reported.",
        BRACKETS_CONTINUE_A_LINE,
        "every_continuation_is_reported",
    ),
]
