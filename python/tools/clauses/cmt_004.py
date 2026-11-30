# python-kind: library
"""The clauses of CMT-004, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CMT-004",
        0,
        "A comment starts with a hash and a space.",
        "a_block_comment",
        "no_space_after_the_hash",
    ),
    (
        "CMT-004",
        0,
        "A tab after the hash fails.",
        "a_block_comment",
        "a_tab_after_the_hash",
    ),
    (
        "CMT-004",
        0,
        "Two hashes with no space fail.",
        "a_block_comment",
        "two_hashes_with_no_space",
    ),
    (
        "CMT-004",
        0,
        "A banner of hashes fails.",
        "a_block_comment",
        "a_banner",
    ),
    (
        "CMT-004",
        0,
        "A doc comment fails.",
        "a_block_comment",
        "a_doc_comment",
    ),
    (
        "CMT-004",
        0,
        "An empty comment line is allowed.",
        "an_empty_comment_line",
        "no_space_after_the_hash",
    ),
    (
        "CMT-004",
        0,
        "More than one space after the hash is allowed.",
        "two_spaces_after_the_hash",
        "no_space_after_the_hash",
    ),
    (
        "CMT-004",
        0,
        "An inline comment has two spaces before the hash.",
        "an_inline_comment_with_two_spaces",
        "one_space_before_an_inline_comment",
    ),
    (
        "CMT-004",
        0,
        "An inline comment with no space before it fails.",
        "an_inline_comment_with_two_spaces",
        "no_space_before_an_inline_comment",
    ),
    (
        "CMT-004",
        0,
        "A tab before an inline comment fails.",
        "an_inline_comment_with_two_spaces",
        "a_tab_before_an_inline_comment",
    ),
    (
        "CMT-004",
        0,
        (
            "More than two spaces before an inline comment is "
            "allowed."
        ),
        "an_inline_comment_with_more_spaces",
        "one_space_before_an_inline_comment",
    ),
    (
        "CMT-004",
        0,
        "An inline comment starts with a hash and a space.",
        "an_inline_comment_with_two_spaces",
        "an_inline_comment_with_no_space_after_the_hash",
    ),
    (
        "CMT-004",
        0,
        "An indented comment is judged like any other.",
        "an_indented_comment",
        "no_space_after_the_hash",
    ),
    (
        "CMT-004",
        0,
        "A shebang on line 1 is allowed.",
        "a_shebang",
        "a_shebang_that_is_not_on_line_1",
    ),
    (
        "CMT-004",
        0,
        "Every comment is reported.",
        "a_block_comment",
        "every_comment_is_reported",
    ),
]
