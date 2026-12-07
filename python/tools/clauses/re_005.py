# python-kind: library
"""The clauses of RE-005, one for each statement."""

__all__ = ["CLAUSES"]

RE_005 = "RE-005"
FORTY_CHARACTERS = "forty_characters"
FORTY_ONE_CHARACTERS = "forty_one_characters"

CLAUSES = [
    (
        RE_005,
        0,
        "A pattern of forty characters is allowed.",
        FORTY_CHARACTERS,
        FORTY_ONE_CHARACTERS,
    ),
    (
        RE_005,
        0,
        "A long pattern with `re.VERBOSE` is allowed.",
        "a_long_verbose_pattern",
        FORTY_ONE_CHARACTERS,
    ),
    (
        RE_005,
        0,
        "A long pattern with `re.X` is allowed.",
        "a_long_verbose_pattern_with_x",
        FORTY_ONE_CHARACTERS,
    ),
    (
        RE_005,
        0,
        "A long pattern with `flags=re.VERBOSE` is allowed.",
        "a_long_verbose_keyword",
        "a_long_match",
    ),
    (
        RE_005,
        0,
        "A short pattern is allowed.",
        "a_short_pattern",
        FORTY_ONE_CHARACTERS,
    ),
    (
        RE_005,
        0,
        "A long bytes pattern with `re.VERBOSE` is allowed.",
        "a_long_bytes_pattern_in_verbose",
        "a_long_bytes_pattern",
    ),
    (
        RE_005,
        0,
        "A pattern of forty-one characters fails.",
        FORTY_CHARACTERS,
        FORTY_ONE_CHARACTERS,
    ),
    (
        RE_005,
        0,
        "A long pattern in a `match` fails.",
        FORTY_CHARACTERS,
        "a_long_match",
    ),
    (
        RE_005,
        0,
        "A long constant fails.",
        FORTY_CHARACTERS,
        "a_long_constant",
    ),
    (
        RE_005,
        0,
        "Another flag does not make a pattern verbose.",
        FORTY_CHARACTERS,
        "another_flag",
    ),
    (
        RE_005,
        0,
        "A long bytes pattern fails.",
        FORTY_CHARACTERS,
        "a_long_bytes_pattern",
    ),
]
