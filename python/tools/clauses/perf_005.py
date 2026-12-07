# python-kind: library
"""The clauses of PERF-005, one for each statement."""

__all__ = ["CLAUSES"]

PERF_005 = "PERF-005"
A_COMPREHENSION = "a_comprehension"
A_LIST_OF_A_COMPREHENSION = "a_list_of_a_comprehension"

CLAUSES = [
    (
        PERF_005,
        0,
        "A comprehension is allowed.",
        A_COMPREHENSION,
        A_LIST_OF_A_COMPREHENSION,
    ),
    (
        PERF_005,
        0,
        "A list of a name is allowed.",
        "a_list_of_a_name",
        A_LIST_OF_A_COMPREHENSION,
    ),
    (
        PERF_005,
        0,
        "A loop over the name is allowed.",
        "a_loop_over_the_name",
        "a_loop_over_a_list",
    ),
    (
        PERF_005,
        0,
        "A list of a set comprehension is allowed.",
        "a_set_comprehension",
        A_LIST_OF_A_COMPREHENSION,
    ),
    (
        PERF_005,
        0,
        "A list of a call is allowed.",
        "a_list_of_a_call",
        A_LIST_OF_A_COMPREHENSION,
    ),
    (
        PERF_005,
        0,
        "A list with a keyword is allowed.",
        "a_list_with_a_keyword",
        A_LIST_OF_A_COMPREHENSION,
    ),
    (
        PERF_005,
        0,
        "`list` around a list comprehension fails.",
        A_COMPREHENSION,
        A_LIST_OF_A_COMPREHENSION,
    ),
    (
        PERF_005,
        0,
        "`list` around a generator fails.",
        A_COMPREHENSION,
        "a_list_of_a_generator",
    ),
    (
        PERF_005,
        0,
        "A loop over `list(x)` fails.",
        A_COMPREHENSION,
        "a_loop_over_a_list",
    ),
    (
        PERF_005,
        0,
        "An async loop over `list(x)` fails.",
        A_COMPREHENSION,
        "an_async_loop_over_a_list",
    ),
    (
        PERF_005,
        0,
        "A comprehension over `list(x)` fails.",
        A_COMPREHENSION,
        "a_comprehension_over_a_list",
    ),
    (
        PERF_005,
        0,
        "A call that breaks both forms has one finding.",
        A_COMPREHENSION,
        "both_in_one_loop",
    ),
]
