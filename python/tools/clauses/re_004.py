# python-kind: library
"""The clauses of RE-004, one for each statement."""

__all__ = ["CLAUSES"]

RE_004 = "RE-004"
A_PATTERN_THAT_COMPILES = "a_pattern_that_compiles"
AN_OPEN_GROUP = "an_open_group"

CLAUSES = [
    (
        RE_004,
        0,
        "A pattern that compiles is allowed.",
        A_PATTERN_THAT_COMPILES,
        AN_OPEN_GROUP,
    ),
    (
        RE_004,
        0,
        "A verbose pattern is compiled as verbose.",
        "a_verbose_pattern",
        AN_OPEN_GROUP,
    ),
    (
        RE_004,
        0,
        "`re.X` counts as `re.VERBOSE`.",
        "a_verbose_pattern_with_x",
        AN_OPEN_GROUP,
    ),
    (
        RE_004,
        0,
        "A constant that compiles is allowed.",
        "a_constant_that_compiles",
        "a_constant",
    ),
    (
        RE_004,
        0,
        "A parameter is not judged.",
        "a_parameter_is_not_judged",
        AN_OPEN_GROUP,
    ),
    (
        RE_004,
        0,
        "A bytes pattern that compiles is allowed.",
        "a_bytes_pattern",
        AN_OPEN_GROUP,
    ),
    (
        RE_004,
        0,
        "An open group fails.",
        A_PATTERN_THAT_COMPILES,
        AN_OPEN_GROUP,
    ),
    (
        RE_004,
        0,
        "An open class fails.",
        A_PATTERN_THAT_COMPILES,
        "an_open_class",
    ),
    (
        RE_004,
        0,
        "The escape `\\z` fails on every interpreter.",
        A_PATTERN_THAT_COMPILES,
        "a_newer_escape",
    ),
    (
        RE_004,
        0,
        "A pattern in a `match` fails.",
        A_PATTERN_THAT_COMPILES,
        "a_match",
    ),
    (
        RE_004,
        0,
        "A constant that does not compile fails.",
        A_PATTERN_THAT_COMPILES,
        "a_constant",
    ),
    (
        RE_004,
        0,
        "A bytes pattern that does not compile fails.",
        A_PATTERN_THAT_COMPILES,
        "a_bytes_pattern",
    ),
    (
        RE_004,
        0,
        "A repeat with nothing to repeat fails.",
        A_PATTERN_THAT_COMPILES,
        "a_bad_repeat",
    ),
]
