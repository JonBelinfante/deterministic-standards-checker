# python-kind: library
"""The clauses of LAY-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "LAY-003",
        0,
        (
            "Each block is four spaces deeper than the block around "
            "it."
        ),
        "four_spaces",
        "two_spaces",
    ),
    (
        "LAY-003",
        0,
        "Eight spaces for one level fail.",
        "four_spaces",
        "eight_spaces",
    ),
    (
        "LAY-003",
        0,
        "A nested block is judged from its parent.",
        "four_spaces",
        "two_more_in_a_nested_block",
    ),
    (
        "LAY-003",
        0,
        "A tab in indentation fails.",
        "four_spaces",
        "a_tab",
    ),
    (
        "LAY-003",
        0,
        "A tab in a continuation line fails.",
        "continuation_lines_are_not_blocks",
        "a_tab_in_a_continuation_line",
    ),
    (
        "LAY-003",
        0,
        (
            "A tab after spaces fails, even when the parser refuses "
            "the file."
        ),
        "four_spaces",
        "tabs_after_spaces",
    ),
    (
        "LAY-003",
        0,
        "A tab before a comment fails.",
        "four_spaces",
        "a_tab_before_a_comment",
    ),
    (
        "LAY-003",
        0,
        "Every block with the wrong step is reported.",
        "four_spaces",
        "every_block_with_the_wrong_step",
    ),
    (
        "LAY-003",
        0,
        "A tab inside a string is text and not indentation.",
        "a_tab_inside_a_string",
        "a_tab_after_a_string_with_a_tab",
    ),
    (
        "LAY-003",
        0,
        "The alignment of a continuation line is not judged.",
        "continuation_lines_are_not_blocks",
        "two_spaces",
    ),
    (
        "LAY-003",
        0,
        "The indentation of a comment is not judged.",
        "a_comment_is_not_a_block",
        "two_spaces",
    ),
    (
        "LAY-003",
        0,
        "The step is judged from the code and not from a comment.",
        "the_step_is_judged_from_the_code_not_the_comment",
        "two_spaces",
    ),
    (
        "LAY-003",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "a_tab",
    ),
]
