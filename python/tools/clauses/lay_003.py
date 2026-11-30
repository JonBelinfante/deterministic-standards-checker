# python-kind: library
"""The clauses of LAY-003, one for each statement."""

__all__ = ["CLAUSES"]

LAY_003 = "LAY-003"
FOUR_SPACES = "four_spaces"
TWO_SPACES = "two_spaces"

CLAUSES = [
    (
        LAY_003,
        0,
        (
            "Each block is four spaces deeper than the block around "
            "it."
        ),
        FOUR_SPACES,
        TWO_SPACES,
    ),
    (
        LAY_003,
        0,
        "Eight spaces for one level fail.",
        FOUR_SPACES,
        "eight_spaces",
    ),
    (
        LAY_003,
        0,
        "A nested block is judged from its parent.",
        FOUR_SPACES,
        "two_more_in_a_nested_block",
    ),
    (
        LAY_003,
        0,
        "A tab in indentation fails.",
        FOUR_SPACES,
        "a_tab",
    ),
    (
        LAY_003,
        0,
        "A tab in a continuation line fails.",
        "continuation_lines_are_not_blocks",
        "a_tab_in_a_continuation_line",
    ),
    (
        LAY_003,
        0,
        (
            "A tab after spaces fails, even when the parser refuses "
            "the file."
        ),
        FOUR_SPACES,
        "tabs_after_spaces",
    ),
    (
        LAY_003,
        0,
        "A tab before a comment fails.",
        FOUR_SPACES,
        "a_tab_before_a_comment",
    ),
    (
        LAY_003,
        0,
        "Every block with the wrong step is reported.",
        FOUR_SPACES,
        "every_block_with_the_wrong_step",
    ),
    (
        LAY_003,
        0,
        "A tab inside a string is text and not indentation.",
        "a_tab_inside_a_string",
        "a_tab_after_a_string_with_a_tab",
    ),
    (
        LAY_003,
        0,
        "The alignment of a continuation line is not judged.",
        "continuation_lines_are_not_blocks",
        TWO_SPACES,
    ),
    (
        LAY_003,
        0,
        "The indentation of a comment is not judged.",
        "a_comment_is_not_a_block",
        TWO_SPACES,
    ),
    (
        LAY_003,
        0,
        "The step is judged from the code and not from a comment.",
        "the_step_is_judged_from_the_code_not_the_comment",
        TWO_SPACES,
    ),
    (
        LAY_003,
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "a_tab",
    ),
]
