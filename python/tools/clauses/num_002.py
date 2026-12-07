# python-kind: library
"""The clauses of NUM-002, one for each statement."""

__all__ = ["CLAUSES"]

NUM_002 = "NUM-002"
TWICE = "twice"
THREE_TIMES = "three_times"

CLAUSES = [
    (
        NUM_002,
        0,
        "A string twice is allowed.",
        TWICE,
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "The empty string is allowed any number of times.",
        "the_empty_string",
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "A docstring is not counted.",
        "docstrings",
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "A part of an f-string is not counted.",
        "parts_of_f_strings",
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "Different strings are allowed.",
        "different_strings",
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "Bytes are not strings.",
        "bytes",
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "A constant used often is allowed.",
        "a_constant",
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "A string three times fails at the third.",
        TWICE,
        THREE_TIMES,
    ),
    (
        NUM_002,
        0,
        "A string four times has one finding.",
        TWICE,
        "four_times",
    ),
    (
        NUM_002,
        0,
        "A string in three functions fails.",
        TWICE,
        "in_functions",
    ),
    (
        NUM_002,
        0,
        "The kind of quote does not matter.",
        TWICE,
        "with_other_quotes",
    ),
    (
        NUM_002,
        0,
        "Each repeated string has a finding.",
        TWICE,
        "two_strings",
    ),
]
