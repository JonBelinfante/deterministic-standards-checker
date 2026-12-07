# python-kind: library
"""The clauses of PERF-002, one for each statement."""

__all__ = ["CLAUSES"]

PERF_002 = "PERF-002"
A_TUPLE = "a_tuple"
A_LIST_OF_NUMBERS = "a_list_of_numbers"

CLAUSES = [
    (
        PERF_002,
        0,
        "A tuple is allowed.",
        A_TUPLE,
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "A set is allowed.",
        "a_set",
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "A list of names is allowed.",
        "a_list_of_names",
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "A test against a name is allowed.",
        "a_name",
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "An empty list is allowed.",
        "an_empty_list",
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "A list on the left is allowed.",
        "a_list_on_the_left",
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "A list with a call in it is allowed.",
        "a_call_in_the_list",
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "A list of numbers fails.",
        A_TUPLE,
        A_LIST_OF_NUMBERS,
    ),
    (
        PERF_002,
        0,
        "`not in` a list literal fails.",
        A_TUPLE,
        "not_in",
    ),
    (
        PERF_002,
        0,
        "A list of tuples fails.",
        A_TUPLE,
        "tuples_in_the_list",
    ),
    (
        PERF_002,
        0,
        "A list with a negative member fails.",
        A_TUPLE,
        "a_negative_member",
    ),
    (
        PERF_002,
        0,
        "A test in an `if` fails.",
        A_TUPLE,
        "in_an_if",
    ),
]
