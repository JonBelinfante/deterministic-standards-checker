# python-kind: library
"""The clauses of ERR-001, one for each statement."""

__all__ = ["CLAUSES"]

ERR_001 = "ERR-001"
A_NAMED_EXCEPTION = "a_named_exception"
A_BARE_EXCEPT = "a_bare_except"

CLAUSES = [
    (
        ERR_001,
        0,
        "A named exception is allowed.",
        A_NAMED_EXCEPTION,
        A_BARE_EXCEPT,
    ),
    (
        ERR_001,
        0,
        "A tuple of exceptions is allowed.",
        "a_tuple_of_exceptions",
        A_BARE_EXCEPT,
    ),
    (
        ERR_001,
        0,
        "A `try` with no handler is allowed.",
        "no_handler",
        A_BARE_EXCEPT,
    ),
    (
        ERR_001,
        0,
        "A bare `except:` fails.",
        A_NAMED_EXCEPTION,
        A_BARE_EXCEPT,
    ),
    (
        ERR_001,
        0,
        "A bare `except:` after a named one fails.",
        A_NAMED_EXCEPTION,
        "a_bare_except_after_a_named_one",
    ),
    (
        ERR_001,
        0,
        "A bare `except:` in a handler fails.",
        A_NAMED_EXCEPTION,
        "a_bare_except_in_a_handler",
    ),
]
