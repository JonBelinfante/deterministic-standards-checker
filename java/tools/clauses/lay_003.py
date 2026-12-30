# python-kind: library
"""The clauses of LAY-003, one for each statement."""

__all__ = ["CLAUSES"]

LAY_003 = "LAY-003"
SPACES_ONLY = "spaces_only"

CLAUSES = [
    (
        LAY_003,
        0,
        "A tab that indents a line fails, at the tab.",
        SPACES_ONLY,
        "tab_indent",
    ),
    (
        LAY_003,
        0,
        "A tab in the middle of a line fails, at the tab.",
        SPACES_ONLY,
        "tab_in_the_middle",
    ),
    (
        LAY_003,
        0,
        "A tab after the code on a line fails, at the tab.",
        SPACES_ONLY,
        "tab_after_code",
    ),
    (
        LAY_003,
        0,
        "A tab inside a string literal fails; `\\t` is the way to write it.",
        "tab_escape_in_string",
        "tab_in_string_literal",
    ),
    (
        LAY_003,
        0,
        "A tab inside a comment fails.",
        SPACES_ONLY,
        "tab_in_comment",
    ),
    (
        LAY_003,
        0,
        "A tab inside a text block fails.",
        SPACES_ONLY,
        "tab_in_text_block",
    ),
    (
        LAY_003,
        0,
        "Once per line: two tabs on one line give one finding.",
        SPACES_ONLY,
        "two_tabs_one_line",
    ),
    (
        LAY_003,
        0,
        "Each line that has a tab gives its own finding.",
        SPACES_ONLY,
        "tabs_on_two_lines",
    ),
]
