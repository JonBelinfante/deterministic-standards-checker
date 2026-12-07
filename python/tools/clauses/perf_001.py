# python-kind: library
"""The clauses of PERF-001, one for each statement."""

__all__ = ["CLAUSES"]

PERF_001 = "PERF-001"
MIN_AND_MAX = "min_and_max"
THE_FIRST = "the_first"

CLAUSES = [
    (
        PERF_001,
        0,
        "`min` and `max` are allowed.",
        MIN_AND_MAX,
        THE_FIRST,
    ),
    (
        PERF_001,
        0,
        "Another index is allowed.",
        "another_index",
        THE_FIRST,
    ),
    (
        PERF_001,
        0,
        "A slice is allowed.",
        "a_slice",
        THE_FIRST,
    ),
    (
        PERF_001,
        0,
        "A call of another name is allowed.",
        "another_call",
        THE_FIRST,
    ),
    (
        PERF_001,
        0,
        "A sorted list that is kept is allowed.",
        "sorted_kept",
        THE_FIRST,
    ),
    (
        PERF_001,
        0,
        "`sorted(x)[0]` fails.",
        MIN_AND_MAX,
        THE_FIRST,
    ),
    (
        PERF_001,
        0,
        "`sorted(x)[-1]` fails.",
        MIN_AND_MAX,
        "the_last",
    ),
    (
        PERF_001,
        0,
        "A sort with a key fails.",
        MIN_AND_MAX,
        "with_a_key",
    ),
    (
        PERF_001,
        0,
        "A sort in reverse order fails.",
        MIN_AND_MAX,
        "reversed_order",
    ),
]
