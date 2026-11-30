# python-kind: library
"""The clauses of ERR-012, one for each statement."""

__all__ = ["CLAUSES"]

ERR_012 = "ERR-012"
A_SUBCLASS = "a_subclass"
ERRNO_EQUAL = "errno_equal"

CLAUSES = [
    (
        ERR_012,
        0,
        "A subclass of `OSError` is allowed.",
        A_SUBCLASS,
        ERRNO_EQUAL,
    ),
    (
        ERR_012,
        0,
        "Another attribute is allowed.",
        "another_attribute",
        ERRNO_EQUAL,
    ),
    (
        ERR_012,
        0,
        "A name called `errno` is allowed.",
        "a_name_called_errno",
        ERRNO_EQUAL,
    ),
    (
        ERR_012,
        0,
        "A constant of the `errno` module is allowed.",
        "the_errno_module",
        ERRNO_EQUAL,
    ),
    (
        ERR_012,
        0,
        "`exc.errno == n` fails.",
        A_SUBCLASS,
        ERRNO_EQUAL,
    ),
    (
        ERR_012,
        0,
        "`n == exc.errno` fails.",
        A_SUBCLASS,
        "errno_on_the_right",
    ),
    (
        ERR_012,
        0,
        "`exc.errno in (...)` fails.",
        A_SUBCLASS,
        "errno_in_a_tuple",
    ),
    (
        ERR_012,
        0,
        "`exc.errno != n` in an `if` fails.",
        A_SUBCLASS,
        "errno_in_an_if",
    ),
    (
        ERR_012,
        0,
        "`.errno` in a chain fails.",
        A_SUBCLASS,
        "errno_in_a_chain",
    ),
]
