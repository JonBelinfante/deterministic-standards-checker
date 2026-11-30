# python-kind: library
"""The clauses of PERF-006, one for each statement."""

__all__ = ["CLAUSES"]

PERF_006 = "PERF-006"
A_JOIN = "a_join"
A_NAME_SET_TO_A_STRING = "a_name_set_to_a_string"
A_STRING_ADDED = "a_string_added"

CLAUSES = [
    (
        PERF_006,
        0,
        "A join is allowed.",
        A_JOIN,
        A_NAME_SET_TO_A_STRING,
    ),
    (
        PERF_006,
        0,
        "A number added in a loop is allowed.",
        "numbers_in_a_loop",
        A_NAME_SET_TO_A_STRING,
    ),
    (
        PERF_006,
        0,
        "A string added outside a loop is allowed.",
        "a_string_outside_a_loop",
        A_STRING_ADDED,
    ),
    (
        PERF_006,
        0,
        "A function defined in a loop is judged on its own.",
        "a_function_in_a_loop",
        A_STRING_ADDED,
    ),
    (
        PERF_006,
        0,
        "A name set in another scope is not known.",
        "a_name_set_elsewhere",
        A_NAME_SET_TO_A_STRING,
    ),
    (
        PERF_006,
        0,
        "A subtraction is allowed.",
        "a_subtraction",
        A_STRING_ADDED,
    ),
    (
        PERF_006,
        0,
        "A name set to a string and added in a loop fails.",
        A_JOIN,
        A_NAME_SET_TO_A_STRING,
    ),
    (
        PERF_006,
        0,
        "A string literal added in a loop fails.",
        A_JOIN,
        A_STRING_ADDED,
    ),
    (
        PERF_006,
        0,
        "An f-string added in a loop fails.",
        A_JOIN,
        "an_f_string_added",
    ),
    (
        PERF_006,
        0,
        "A `str()` added in a loop fails.",
        A_JOIN,
        "a_conversion_added",
    ),
    (
        PERF_006,
        0,
        "A `while` loop fails.",
        A_JOIN,
        "in_a_while_loop",
    ),
    (
        PERF_006,
        0,
        "An async loop fails.",
        A_JOIN,
        "in_an_async_loop",
    ),
    (
        PERF_006,
        0,
        "A nested loop has one finding.",
        A_JOIN,
        "in_a_nested_loop",
    ),
    (
        PERF_006,
        0,
        "A loop at module level fails.",
        A_JOIN,
        "at_module_level",
    ),
    (
        PERF_006,
        0,
        "An attribute that gets a string fails.",
        A_JOIN,
        "an_attribute_with_a_string",
    ),
]
