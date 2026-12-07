# python-kind: library
"""The clauses of IDIOM-001, one for each statement."""

__all__ = ["CLAUSES"]

IDIOM_001 = "IDIOM-001"
ENUMERATE = "enumerate"
A_LOOP = "a_loop"

CLAUSES = [
    (
        IDIOM_001,
        0,
        "A loop over `enumerate` is allowed.",
        ENUMERATE,
        A_LOOP,
    ),
    (
        IDIOM_001,
        0,
        "A loop over `range` of a number is allowed.",
        "range_of_a_number",
        A_LOOP,
    ),
    (
        IDIOM_001,
        0,
        "A `range` with two arguments is allowed.",
        "range_with_two_arguments",
        A_LOOP,
    ),
    (
        IDIOM_001,
        0,
        "A `range(len(x))` outside a loop is allowed.",
        "len_outside_a_loop",
        A_LOOP,
    ),
    (
        IDIOM_001,
        0,
        "A `for` over `range(len(x))` fails.",
        ENUMERATE,
        A_LOOP,
    ),
    (
        IDIOM_001,
        0,
        "An async `for` over `range(len(x))` fails.",
        ENUMERATE,
        "an_async_loop",
    ),
    (
        IDIOM_001,
        0,
        "A comprehension over `range(len(x))` fails.",
        ENUMERATE,
        "a_comprehension",
    ),
    (
        IDIOM_001,
        0,
        "A generator over `range(len(x))` fails.",
        ENUMERATE,
        "a_generator",
    ),
]
