# python-kind: library
"""The clauses of PERF-003, one for each statement."""

__all__ = ["CLAUSES"]

PERF_003 = "PERF-003"
THE_VALUE_ITSELF = "the_value_itself"
EQUAL_TO_ZERO = "equal_to_zero"
A_BARE_LENGTH = "a_bare_length"

CLAUSES = [
    (
        PERF_003,
        0,
        "The value itself is allowed.",
        THE_VALUE_ITSELF,
        "in_an_if",
    ),
    (
        PERF_003,
        0,
        "`not x` is allowed.",
        "not_the_value",
        EQUAL_TO_ZERO,
    ),
    (
        PERF_003,
        0,
        "A length compared with another number is allowed.",
        "another_length",
        EQUAL_TO_ZERO,
    ),
    (
        PERF_003,
        0,
        "A length that is kept is allowed.",
        "a_length_that_is_kept",
        A_BARE_LENGTH,
    ),
    (
        PERF_003,
        0,
        "A length that is not equal to zero is allowed.",
        "not_equal_to_zero",
        "greater_than_zero",
    ),
    (
        PERF_003,
        0,
        "A `len` with two arguments is allowed.",
        "two_arguments",
        A_BARE_LENGTH,
    ),
    (
        PERF_003,
        0,
        "A call of another name is allowed.",
        "another_call",
        A_BARE_LENGTH,
    ),
    (
        PERF_003,
        0,
        "A length less than a number is allowed.",
        "less_than",
        EQUAL_TO_ZERO,
    ),
    (
        PERF_003,
        0,
        "`len(x) == 0` fails.",
        THE_VALUE_ITSELF,
        EQUAL_TO_ZERO,
    ),
    (
        PERF_003,
        0,
        "`len(x) > 0` fails.",
        THE_VALUE_ITSELF,
        "greater_than_zero",
    ),
    (
        PERF_003,
        0,
        "A length compared with zero in an `if` fails.",
        THE_VALUE_ITSELF,
        "in_an_if",
    ),
    (
        PERF_003,
        0,
        "`if len(x):` fails.",
        THE_VALUE_ITSELF,
        A_BARE_LENGTH,
    ),
    (
        PERF_003,
        0,
        "`while len(x):` fails.",
        THE_VALUE_ITSELF,
        "a_bare_length_in_a_loop",
    ),
    (
        PERF_003,
        0,
        "`not len(x)` fails.",
        THE_VALUE_ITSELF,
        "a_negated_length",
    ),
    (
        PERF_003,
        0,
        "A bare length in an `assert` fails.",
        THE_VALUE_ITSELF,
        "a_length_in_an_assert",
    ),
    (
        PERF_003,
        0,
        "A bare length in an `if` expression fails.",
        THE_VALUE_ITSELF,
        "a_length_in_an_if_expression",
    ),
]
