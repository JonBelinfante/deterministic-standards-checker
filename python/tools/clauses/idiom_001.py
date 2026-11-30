# python-kind: library
"""The clauses of IDIOM-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "IDIOM-001",
        0,
        "A loop over `enumerate` is allowed.",
        "enumerate",
        "a_loop",
    ),
    (
        "IDIOM-001",
        0,
        "A loop over `range` of a number is allowed.",
        "range_of_a_number",
        "a_loop",
    ),
    (
        "IDIOM-001",
        0,
        "A `range` with two arguments is allowed.",
        "range_with_two_arguments",
        "a_loop",
    ),
    (
        "IDIOM-001",
        0,
        "A `range(len(x))` outside a loop is allowed.",
        "len_outside_a_loop",
        "a_loop",
    ),
    (
        "IDIOM-001",
        0,
        "A `for` over `range(len(x))` fails.",
        "enumerate",
        "a_loop",
    ),
    (
        "IDIOM-001",
        0,
        "An async `for` over `range(len(x))` fails.",
        "enumerate",
        "an_async_loop",
    ),
    (
        "IDIOM-001",
        0,
        "A comprehension over `range(len(x))` fails.",
        "enumerate",
        "a_comprehension",
    ),
    (
        "IDIOM-001",
        0,
        "A generator over `range(len(x))` fails.",
        "enumerate",
        "a_generator",
    ),
]
