# python-kind: library
"""The clauses of TYPE-007, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_007 = "TYPE-007"
ORDINARY_COMMENTS = "ordinary_comments"
AN_INLINE_TYPE_COMMENT = "an_inline_type_comment"

CLAUSES = [
    (
        TYPE_007,
        0,
        "A comment that is a note is allowed.",
        ORDINARY_COMMENTS,
        AN_INLINE_TYPE_COMMENT,
    ),
    (
        TYPE_007,
        0,
        "An inline `# type:` comment fails.",
        ORDINARY_COMMENTS,
        AN_INLINE_TYPE_COMMENT,
    ),
    (
        TYPE_007,
        0,
        "A `# type:` comment on its own line fails.",
        ORDINARY_COMMENTS,
        "an_own_line_type_comment",
    ),
    (
        TYPE_007,
        0,
        "A `# type: ignore` fails.",
        ORDINARY_COMMENTS,
        "a_type_ignore",
    ),
    (
        TYPE_007,
        0,
        "A signature type comment fails.",
        ORDINARY_COMMENTS,
        "a_signature_type_comment",
    ),
    (
        TYPE_007,
        0,
        "A type comment with no space after the hash fails.",
        ORDINARY_COMMENTS,
        "no_space_after_the_hash",
    ),
    (
        TYPE_007,
        0,
        "A string that holds `# type:` is not a comment.",
        "type_in_a_string",
        AN_INLINE_TYPE_COMMENT,
    ),
    (
        TYPE_007,
        0,
        "Every type comment is reported.",
        ORDINARY_COMMENTS,
        "every_comment_is_reported",
    ),
]
