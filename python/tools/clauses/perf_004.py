# python-kind: library
"""The clauses of PERF-004, one for each statement."""

__all__ = ["CLAUSES"]

PERF_004 = "PERF-004"
A_GENERATOR = "a_generator"
ANY_OF_A_COMPREHENSION = "any_of_a_comprehension"

CLAUSES = [
    (
        PERF_004,
        0,
        "A generator is allowed.",
        A_GENERATOR,
        ANY_OF_A_COMPREHENSION,
    ),
    (
        PERF_004,
        0,
        "A name is allowed.",
        "a_name",
        "all_of_a_comprehension",
    ),
    (
        PERF_004,
        0,
        "A call with two arguments is allowed.",
        "two_arguments",
        ANY_OF_A_COMPREHENSION,
    ),
    (
        PERF_004,
        0,
        "Another call with a list is allowed.",
        "another_call",
        ANY_OF_A_COMPREHENSION,
    ),
    (
        PERF_004,
        0,
        "A tuple is allowed.",
        "a_tuple",
        "any_of_a_list",
    ),
    (
        PERF_004,
        0,
        "`any` of a list comprehension fails.",
        A_GENERATOR,
        ANY_OF_A_COMPREHENSION,
    ),
    (
        PERF_004,
        0,
        "`all` of a list comprehension fails.",
        A_GENERATOR,
        "all_of_a_comprehension",
    ),
    (
        PERF_004,
        0,
        "`any` of a list display fails.",
        A_GENERATOR,
        "any_of_a_list",
    ),
    (
        PERF_004,
        0,
        "`all` of an empty list fails.",
        A_GENERATOR,
        "all_of_an_empty_list",
    ),
]
