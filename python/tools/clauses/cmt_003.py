# python-kind: library
"""The clauses of CMT-003, one for each statement."""

__all__ = ["CLAUSES"]

CMT_003 = "CMT-003"
NO_DECLARATION = "no_declaration"
EMACS_STYLE = "emacs_style"

CLAUSES = [
    (
        CMT_003,
        0,
        "A file with no encoding line is allowed.",
        NO_DECLARATION,
        EMACS_STYLE,
    ),
    (
        CMT_003,
        0,
        "The Emacs form `-*- coding` fails.",
        NO_DECLARATION,
        EMACS_STYLE,
    ),
    (
        CMT_003,
        0,
        "The form `coding:` on the first two lines fails.",
        NO_DECLARATION,
        "plain_colon",
    ),
    (
        CMT_003,
        0,
        "The form `coding=` on the first two lines fails.",
        NO_DECLARATION,
        "plain_equals",
    ),
    (
        CMT_003,
        0,
        "Another encoding fails too.",
        NO_DECLARATION,
        "another_encoding",
    ),
    (
        CMT_003,
        0,
        "An editor line with an encoding fails.",
        "an_editor_line_with_no_encoding",
        "an_editor_line_with_an_encoding",
    ),
    (
        CMT_003,
        0,
        "The Emacs form fails on any line.",
        NO_DECLARATION,
        "emacs_style_later_in_the_file",
    ),
    (
        CMT_003,
        0,
        "The line after a shebang is read by Python.",
        NO_DECLARATION,
        "after_a_shebang",
    ),
    (
        CMT_003,
        0,
        (
            "Text about coding, or a later `coding:` comment, is "
            "allowed."
        ),
        "coding_in_prose_later",
        EMACS_STYLE,
    ),
    (
        CMT_003,
        0,
        "An editor line with no encoding is allowed.",
        "an_editor_line_with_no_encoding",
        EMACS_STYLE,
    ),
]
