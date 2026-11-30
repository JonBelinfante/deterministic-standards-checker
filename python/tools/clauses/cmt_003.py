# python-kind: library
"""The clauses of CMT-003, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "CMT-003",
        0,
        "A file with no encoding line is allowed.",
        "no_declaration",
        "emacs_style",
    ),
    (
        "CMT-003",
        0,
        "The Emacs form `-*- coding` fails.",
        "no_declaration",
        "emacs_style",
    ),
    (
        "CMT-003",
        0,
        "The form `coding:` on the first two lines fails.",
        "no_declaration",
        "plain_colon",
    ),
    (
        "CMT-003",
        0,
        "The form `coding=` on the first two lines fails.",
        "no_declaration",
        "plain_equals",
    ),
    (
        "CMT-003",
        0,
        "Another encoding fails too.",
        "no_declaration",
        "another_encoding",
    ),
    (
        "CMT-003",
        0,
        "An editor line with an encoding fails.",
        "an_editor_line_with_no_encoding",
        "an_editor_line_with_an_encoding",
    ),
    (
        "CMT-003",
        0,
        "The Emacs form fails on any line.",
        "no_declaration",
        "emacs_style_later_in_the_file",
    ),
    (
        "CMT-003",
        0,
        "The line after a shebang is read by Python.",
        "no_declaration",
        "after_a_shebang",
    ),
    (
        "CMT-003",
        0,
        (
            "Text about coding, or a later `coding:` comment, is "
            "allowed."
        ),
        "coding_in_prose_later",
        "emacs_style",
    ),
    (
        "CMT-003",
        0,
        "An editor line with no encoding is allowed.",
        "an_editor_line_with_no_encoding",
        "emacs_style",
    ),
]
