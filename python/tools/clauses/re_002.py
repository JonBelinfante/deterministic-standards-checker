# python-kind: library
"""The clauses of RE-002, one for each statement."""

__all__ = ["CLAUSES"]

RE_002 = "RE-002"
A_RAW_STRING = "a_raw_string"
A_PLAIN_STRING = "a_plain_string"

CLAUSES = [
    (
        RE_002,
        0,
        "A raw string is allowed.",
        A_RAW_STRING,
        A_PLAIN_STRING,
    ),
    (
        RE_002,
        0,
        "A raw bytes literal is allowed.",
        "a_raw_bytes",
        "a_bytes_string",
    ),
    (
        RE_002,
        0,
        "An upper-case `R` is allowed.",
        "an_upper_case_prefix",
        A_PLAIN_STRING,
    ),
    (
        RE_002,
        0,
        "A raw constant is allowed.",
        "a_raw_constant",
        "a_plain_constant",
    ),
    (
        RE_002,
        0,
        "A raw string with a second part is allowed.",
        "a_raw_string_with_a_second_part",
        A_PLAIN_STRING,
    ),
    (
        RE_002,
        0,
        "An f-string is left to RE-001.",
        "an_f_string_is_for_re_001",
        A_PLAIN_STRING,
    ),
    (
        RE_002,
        0,
        "A string with an escaped backslash fails.",
        A_RAW_STRING,
        "an_escaped_backslash",
    ),
    (
        RE_002,
        0,
        "A plain string fails.",
        A_RAW_STRING,
        A_PLAIN_STRING,
    ),
    (
        RE_002,
        0,
        "A bytes string fails.",
        A_RAW_STRING,
        "a_bytes_string",
    ),
    (
        RE_002,
        0,
        "A plain constant fails.",
        A_RAW_STRING,
        "a_plain_constant",
    ),
    (
        RE_002,
        0,
        "A string in a `match` fails.",
        A_RAW_STRING,
        "a_match",
    ),
    (
        RE_002,
        0,
        "A string with the `u` prefix fails.",
        A_RAW_STRING,
        "a_unicode_prefix",
    ),
]
