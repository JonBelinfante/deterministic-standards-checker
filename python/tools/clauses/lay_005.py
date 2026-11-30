# python-kind: library
"""The clauses of LAY-005, one for each statement."""

__all__ = ["CLAUSES"]

LAY_005 = "LAY-005"
SAMPLE_79_CHARACTERS = "79_characters"

CLAUSES = [
    (
        LAY_005,
        0,
        "A line of 79 characters passes and one of 80 fails.",
        SAMPLE_79_CHARACTERS,
        "80_characters",
    ),
    (
        LAY_005,
        0,
        "Characters are counted, not bytes.",
        "79_wide_characters",
        "80_wide_characters",
    ),
    (
        LAY_005,
        0,
        "An inline comment counts toward the line.",
        SAMPLE_79_CHARACTERS,
        "an_inline_comment_counts",
    ),
    (
        LAY_005,
        0,
        "A line with only a URL, in a comment, is exempt.",
        "a_url_only_comment",
        "a_url_with_words",
    ),
    (
        LAY_005,
        0,
        "A line with only a URL, in a docstring, is exempt.",
        "a_url_only_line",
        "a_url_with_words",
    ),
    (
        LAY_005,
        0,
        "A line with only a string and no white space is exempt.",
        "a_string_only_line",
        "a_string_with_spaces",
    ),
    (
        LAY_005,
        0,
        "Every long line is reported.",
        SAMPLE_79_CHARACTERS,
        "every_long_line_is_reported",
    ),
    (
        LAY_005,
        0,
        "A test is judged too.",
        SAMPLE_79_CHARACTERS,
        "a_test_is_judged_too",
    ),
    (
        LAY_005,
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "80_characters",
    ),
]
