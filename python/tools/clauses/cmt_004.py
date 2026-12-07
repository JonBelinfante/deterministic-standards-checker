# python-kind: library
"""The clauses of CMT-004, one for each statement."""

__all__ = ["CLAUSES"]

CMT_004 = "CMT-004"
A_BLOCK_COMMENT = "a_block_comment"
NO_SPACE_AFTER_THE_HASH = "no_space_after_the_hash"
AN_INLINE_COMMENT_WITH_TWO_SPACES = "an_inline_comment_with_two_spaces"

CLAUSES = [
    (
        CMT_004,
        0,
        "A comment starts with a hash and a space.",
        A_BLOCK_COMMENT,
        NO_SPACE_AFTER_THE_HASH,
    ),
    (
        CMT_004,
        0,
        "A tab after the hash fails.",
        A_BLOCK_COMMENT,
        "a_tab_after_the_hash",
    ),
    (
        CMT_004,
        0,
        "Two hashes with no space fail.",
        A_BLOCK_COMMENT,
        "two_hashes_with_no_space",
    ),
    (
        CMT_004,
        0,
        "A banner of hashes fails.",
        A_BLOCK_COMMENT,
        "a_banner",
    ),
    (
        CMT_004,
        0,
        "A doc comment fails.",
        A_BLOCK_COMMENT,
        "a_doc_comment",
    ),
    (
        CMT_004,
        0,
        "An empty comment line is allowed.",
        "an_empty_comment_line",
        NO_SPACE_AFTER_THE_HASH,
    ),
    (
        CMT_004,
        0,
        "More than one space after the hash is allowed.",
        "two_spaces_after_the_hash",
        NO_SPACE_AFTER_THE_HASH,
    ),
    (
        CMT_004,
        0,
        "An inline comment has two spaces before the hash.",
        AN_INLINE_COMMENT_WITH_TWO_SPACES,
        "one_space_before_an_inline_comment",
    ),
    (
        CMT_004,
        0,
        "An inline comment with no space before it fails.",
        AN_INLINE_COMMENT_WITH_TWO_SPACES,
        "no_space_before_an_inline_comment",
    ),
    (
        CMT_004,
        0,
        "A tab before an inline comment fails.",
        AN_INLINE_COMMENT_WITH_TWO_SPACES,
        "a_tab_before_an_inline_comment",
    ),
    (
        CMT_004,
        0,
        (
            "More than two spaces before an inline comment is "
            "allowed."
        ),
        "an_inline_comment_with_more_spaces",
        "one_space_before_an_inline_comment",
    ),
    (
        CMT_004,
        0,
        "An inline comment starts with a hash and a space.",
        AN_INLINE_COMMENT_WITH_TWO_SPACES,
        "an_inline_comment_with_no_space_after_the_hash",
    ),
    (
        CMT_004,
        0,
        "An indented comment is judged like any other.",
        "an_indented_comment",
        NO_SPACE_AFTER_THE_HASH,
    ),
    (
        CMT_004,
        0,
        "A shebang on line 1 is allowed.",
        "a_shebang",
        "a_shebang_that_is_not_on_line_1",
    ),
    (
        CMT_004,
        0,
        "Every comment is reported.",
        A_BLOCK_COMMENT,
        "every_comment_is_reported",
    ),
]
