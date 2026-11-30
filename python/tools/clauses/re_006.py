# python-kind: library
"""The clauses of RE-006, one for each statement."""

__all__ = ["CLAUSES"]

RE_006 = "RE-006"
A_PLAIN_REPEAT = "a_plain_repeat"
PLUS_PLUS = "plus_plus"

CLAUSES = [
    (
        RE_006,
        0,
        "A group that repeats is allowed.",
        A_PLAIN_REPEAT,
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "A group with a repeat inside is allowed.",
        "a_group_with_a_repeat",
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "Two repeats side by side are allowed.",
        "two_repeats",
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "An optional group is allowed.",
        "an_optional_group",
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "A repeat in a class is not a repeat.",
        "a_class",
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "An escaped plus is not a repeat.",
        "an_escaped_plus",
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "`(a+)+` fails.",
        A_PLAIN_REPEAT,
        PLUS_PLUS,
    ),
    (
        RE_006,
        0,
        "`(a*)*` fails.",
        A_PLAIN_REPEAT,
        "star_star",
    ),
    (
        RE_006,
        0,
        "`(.*)*` fails.",
        A_PLAIN_REPEAT,
        "dot_star_star",
    ),
    (
        RE_006,
        0,
        "A non-capturing group fails.",
        A_PLAIN_REPEAT,
        "a_non_capturing_group",
    ),
    (
        RE_006,
        0,
        "An open range fails.",
        A_PLAIN_REPEAT,
        "an_open_range",
    ),
    (
        RE_006,
        0,
        "Two levels fail.",
        A_PLAIN_REPEAT,
        "two_levels",
    ),
    (
        RE_006,
        0,
        "A pattern in a `match` fails.",
        A_PLAIN_REPEAT,
        "in_a_match",
    ),
    (
        RE_006,
        0,
        "A constant fails.",
        A_PLAIN_REPEAT,
        "a_constant",
    ),
]
