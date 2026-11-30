# python-kind: library
"""The clauses of TYPE-007, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-007",
        0,
        "A comment that is a note is allowed.",
        "ordinary_comments",
        "an_inline_type_comment",
    ),
    (
        "TYPE-007",
        0,
        "An inline `# type:` comment fails.",
        "ordinary_comments",
        "an_inline_type_comment",
    ),
    (
        "TYPE-007",
        0,
        "A `# type:` comment on its own line fails.",
        "ordinary_comments",
        "an_own_line_type_comment",
    ),
    (
        "TYPE-007",
        0,
        "A `# type: ignore` fails.",
        "ordinary_comments",
        "a_type_ignore",
    ),
    (
        "TYPE-007",
        0,
        "A signature type comment fails.",
        "ordinary_comments",
        "a_signature_type_comment",
    ),
    (
        "TYPE-007",
        0,
        "A type comment with no space after the hash fails.",
        "ordinary_comments",
        "no_space_after_the_hash",
    ),
    (
        "TYPE-007",
        0,
        "A string that holds `# type:` is not a comment.",
        "type_in_a_string",
        "an_inline_type_comment",
    ),
    (
        "TYPE-007",
        0,
        "Every type comment is reported.",
        "ordinary_comments",
        "every_comment_is_reported",
    ),
]
